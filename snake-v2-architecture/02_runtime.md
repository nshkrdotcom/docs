# Runtime ownership, failure and recovery

## Scope of the executable specification

`Snakepit.Pool.Model.step/3` is the decision authority in pure form. It consumes events and caller-supplied local monotonic time and returns state plus ordered effects. Its tests exercise scheduling, fences, close, expiration, duplicate delivery and physical retirement. The OTP coordinator currently implements genuine scope ownership and monitor cleanup but refuses external execution. The production effect interpreter, workers, timer integration, durable custody and gRPC channel are deliberately unimplemented. They must implement the semantics below; substituting a successful mock behind the public API would violate the design.

The model is not a second live scheduler. The coordinator holds exactly one model value. Effect operations report observations back with immutable epoch/route/attempt identity. They never edit capacity, bind scopes, assign replacement generations or reply independently to callers. `:dispatch` means execution may occur; even a task failure between that decision and an unacknowledged write is conservatively unknown. A proven failure before any dispatch decision is rejected. There is no attempt to infer non-execution from a transport's vague error string.

## State owners and lifetime

| State/resource | Sole owner | Identity/lifetime | Recovery and guarantee |
| --- | --- | --- | --- |
| Host configuration and environment selection | Consumer application | Explicit Runtime instance and deployment environment digest | Immutable validated configuration; no process-global environment changes. |
| Registry entries | Runtime Registry | Local process names only | Loss restarts dependent pools; never a distributed ownership service. |
| Pending requests, scope binding, physical leases | One coordinator per pool | Pool epoch; exact worker route; fresh attempt | Cohort loss invalidates epoch. No reconstruction of guest state from logical names. |
| Caller/scope relationship | Coordinator monitor table | Local PID plus exact scope | Owner death closes or retires; handing a struct to another PID grants nothing. |
| Channel and active protocol exchange | One temporary worker per physical guest | Immutable Route and attempt | Loss reports uncertainty and retirement; never check in an unknown worker. |
| Blocking start/cleanup/control work | Bounded cohort Task.Supervisor tasks | Parent cohort plus operation token | No unowned `Task.start` fallback; task loss is an event, not proof of guest death. |
| Launch reservation and unresolved cleanup | Per-pool custodian plus durable intent files | Stable instance, host invocation, pool, launch token, exact service receipt | Custodian survives cohort reset. On its loss the cohort stops; recovery precedes new launches. |
| Actual guest process tree | Existing systemd service/cgroup authority | Boot ID, unit, InvocationID, contained cgroup | Kill/stop receipt alone is insufficient; prove the original contained workload absent. |
| Objects/cursors and their aliases | Guest language adapter | Full Route + scope + opaque resource token | Explicit release, whole-scope close or verified worker retirement. |
| Metrics/exporters | Host observability branch | Derived facts | Their failure cannot acquire ownership or restart a pool. |

The only crash-durable local truth is the obligation to reclaim a launched workload. Requests, queues, returned values, scopes and active leases are volatile. This is not durable job execution. Writing a request to disk would not make an external effect exactly once. [Sources: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/03-otp-state.md`; `snake20261127.zip::snakepit_bridge_slop_report/snakepit/0200_rebuild_vision.md`; `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/snakepit_refactor_nexus/0011_The_Nucleus_Architecture.md`.]

## Admission, ordering and completion

A request is validated against the owning pool before it can reserve a slot: structured identity, current local authority/epoch, caller authority, scope phase, nested-handle provenance, supported operation capabilities, deadline and resource charge. Names from wire/user data remain binaries; only compile-time code creates module/field/error atoms. Ready supplies supported dialect/version pairs and optional capability names. The model requires an exact dialect/version match and all capabilities requested by the caller. It validates the opcode as a bounded identifier. The selected dialect adapter owns opcode meanings and rejects an unknown opcode before invoking user code.

Admission, first strict-scope assignment, attempt allocation and lease reservation form one coordinator transition. A pending request owns no worker. A bound scope can use only its exact incarnation, and only one request runs in that scope. Initial workers each offer exactly one execution slot. A busy bound scope therefore waits or expires; it never falls back to another worker. Stateless work can use any compatible ready worker. Ordering is FIFO among eligible requests, so an unavailable strict scope does not block unrelated scopes. Cleanup for a closing scope takes the worker's next free serial turn before new ordinary work. No priority/rebalancing/aging mechanism is included.

The public request ID is unique among live requests and is supplied by the caller. It is not an idempotency key. The coordinator also assigns a fresh pool-local attempt ID, fenced by the complete worker route. IDs are never used to find and cancel another caller's live request. There is no unbounded historical completion/deduplication table; old attempts fail the current lease comparison. The instance and epoch prevent an old counter value from matching a new run.

The finished client also has an explicit asynchronous owner surface: `start_request/2` returns an accepted local Ticket or a rejected/unknown Outcome; `await/1` waits for that Ticket; existing `cancel/2` addresses the owner's live request. This is needed by long-lived scope owners that must remain responsive to close/cancel. Spawning a different PID to submit an owner-only scope is not a valid substitute. No per-ticket process is added. The synchronous `submit/2` remains the convenience path for callers that need no intervening control.

A Ticket is explicitly local: it contains the owner PID, local server, request ID, pool epoch, deadline and owner-created reply alias. It is not part of the portable value algebra. Start must establish the alias before sending, and a terminal may arrive before the admission acknowledgment. Both waits use the original deadline; loss of admission acknowledgment after send is unknown, not definite rejection. The owner can cancel a started request before awaiting it. Await/cancel never transfer ownership to a recipient of the Ticket, and alias abandonment cannot release physical capacity. Caller death or abandonment is handled by authoritative monitor/deadline transitions. The queue/worker ceilings bound accepted tickets; no completion-history store is added. These entrypoints are declared but unavailable in the skeleton, so they never return a fake accepted Ticket.

| Observable point | Caller result | Capacity/resources |
| --- | --- | --- |
| Invalid input, expired before dispatch, overload or incompatible capability | `rejected` with stable diagnostic | No guest effect; no physical lease acquired. |
| Valid acknowledged result | `completed` with value | Release the matching execution lease once; scope handles remain live. |
| Valid acknowledged guest exception | `completed` with bounded error | Guest handler ceased; ordinary exception does not automatically destroy its scope. |
| Deadline/cancel/caller loss after dispatch, channel loss, invalid result/protocol | `unknown` if a caller remains | Worker enters irreversible retiring state; reject queued bound work; invalidate all its scopes. |
| Late/duplicate completion, ready or cleanup | No second terminal response | Cannot alter a mismatching lease, scope or generation. |
| Verified original worker absence | No rewrite of already returned result | Remove physical debt and invalidate resources; authorize a fresh generation. |

`unknown` does not mean an effect failed. A guest may have written a file or called another service. Retirement prevents reuse of contaminated local execution state; it does not roll back those effects or terminate remote services spawned through unrelated authorities. The API has no transparent replay, alternate-worker retry or rebind for such work. A domain that needs reconciliation owns its effect identity and deduplication at the effect target.

## Deadlines and local calls

The local public deadline is an absolute value on the receiving BEAM's monotonic clock; negative readings are valid. Relative timeout configuration is converted exactly once. Every model event expires elapsed requests before processing other effects, including a queued wakeup or delayed completion. A completion received after the deadline therefore cannot become a successful response simply because the timer arrived late. Wire dispatch carries only the remaining duration; the receiving guest derives a deadline on its own clock.

The final coordinator shell owns one timer for its earliest live deadline, tagged with pool epoch and timer generation. It recomputes that timer after transitions and ignores old ticks. Close/cleanup/start handshake operations have separate finite control deadlines. A missing cleanup acknowledgment at that deadline retires the worker; it never removes the obligation. Timer expiry causes decisions; it is not physical cancellation proof. Timer/effect integration remains explicitly unimplemented in the skeleton.

`Snakepit.submit/2` computes the remaining milliseconds on the receiving BEAM clock before issuing the local call. An elapsed deadline is rejected before submission. The facade also rejects a remaining duration above 4,294,967,295 ms, the largest finite timer value supported by this API. It passes the remaining duration to `GenServer.call/3`, which uses process aliases on the supported OTP versions. A timed-out call returns `unknown/deadline`; lost coordinator contact returns `unknown/runtime_lost`. Neither response releases a lease. Scope controls currently use an unbounded local call and perform only local bookkeeping. The coordinator’s earliest-deadline timer and its external effect integration still require implementation and live BEAM verification.

## Scopes and cleanup

A scope is explicit, strict and owned by its creator. There are no implicit auto-created scopes, transparent shared ownership, lexical ownership transfer or best-effort affinity modes in version 1. The first admitted request binds the scope; opening a scope alone launches no guest. Scope close has these semantics:

1. Atomically change open to closing and reject pending work for it.
2. Explicit close allows an already accepted request to reach its existing finite deadline. Owner death cancels the active request and retires its worker, even if explicit close had already started.
3. When quiescent, take the worker's serial lease for an exact `(route, scope, close_id)` cleanup. Guest drops callbacks, closes cursors and removes all resources for precisely that scope.
4. Only the matching acknowledgment or verified worker absence completes the obligation. The model retains pending cleanup in the scope and worker lease. A production control failure or cleanup timeout must retire the worker; the closed skeleton has no external cleanup timer or public debt inspector.

Closing an unbound unused scope can complete locally. Scope IDs are unique, not reusable display names. Full route equality is required; string-prefix cleanup is forbidden. Retiring one worker invalidates all scopes attached to its heap, not just the request that timed out. Unrelated workers/pools survive. Repeated close while still closing is idempotent; a forgotten closed scope may report stale rather than retaining an eternal tombstone.

Finite scope count and guest object count bound forgotten live-owner scopes. There is no idle TTL in the initial public API. Historical TTL's resource-reclamation motivation is retained through explicit close, owner monitoring, capacity rejection and shutdown; silently expiring a still-owned scope is deferred. This is a deliberate availability/semantics choice, not accidental loss of a cleanup mechanism. [Sources: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md`, F13; `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/04-runtime-lifecycle.md`, R-01–R-07.]

## External lifetime: selected Linux profile

The initial finished production profile requires Linux cgroup v2, a systemd-managed BEAM host service, permission to create a constrained transient guest service, a private local filesystem with tested atomic replace/fsync behavior, and an exclusive instance directory. A standalone shell or another operating system is not silently assigned weaker guarantees. Such environments can run offline compiler/model/guest tests; production execution remains unsupported until a separately qualified lifecycle provider exists.

The provider is deliberately a narrow client of the existing service manager. It does not ship a new native launcher, generic process platform, nested reaper, process-group-only watchdog or another Hex package.

**Durable reservation.** Before calling `StartTransientUnit`, the custodian writes an immutable intent under its private instance/pool directory using exclusive create, complete write, file sync, atomic promotion and directory sync. The record includes schema, stable instance/authority, host service and host invocation, BEAM run/pool epoch, globally fresh launch token, intended unique unit name, endpoint identity and configuration digest. No credential is logged. Startup establishes exclusive local ownership of that directory; unknown lock/host liveness fails closed. Reconciliation owns an intent even if launch never completed. No launch is allowed without a committed recoverable identity.

**Launch.** The service manager creates the cgroup before executing the guest. It receives a literal argv vector, explicit environment and limits; no shell interpolation. The unit is bound to and ordered after the host service, uses control-group termination, has no delegated cgroup hierarchy, and cannot migrate its tasks or ask a privileged service to bypass its containment contract. The guest has no cgroup write/admin authority. Record the observed boot ID, unit name, InvocationID and cgroup receipt, then validate the private endpoint, per-launch credential, environment digest, contract and capabilities. Only that complete evidence permits a ready event.

**Reclamation.** Resolve only the recorded unit/invocation; never kill by process-name matching or a PID alone. Stop the service with bounded TERM/grace/KILL policy, then observe its original cgroup subtree as unpopulated under the same boot/receipt or establish its verified disappearance under the service-manager contract. A successful stop call, exited wrapper PID, empty in-memory registry or closed Port is not that evidence. A reused unit with another InvocationID is not the old workload and must not be killed as if it were. Permission failure, missing evidence or ambiguous identity retains the intent and quarantines the slot. After verified absence, delete/tombstone the exact intent with directory synchronization.

**Recovery.** Custodian restart treats all old cohort intents as obligations, including records formerly marked active in the same BEAM run. New pool epoch does not license abandoning them. Reconciliation happens in bounded tasks after startup, behind a capacity barrier; it does not block the supervisor's init callback with scans/kills. Hard BEAM termination leaves systemd's host/guest dependency responsible for stopping contained workloads. On return, the journal verifies actual cessation before replacement. Host reboot changes boot identity and terminates old local processes, but cannot prove an external service effect was undone.

This profile claims contained local process cessation, not adversarial sandboxing, tenant isolation, VM fault isolation from NIFs, or cancellation of remote side effects. systemd/cgroup settings are necessary inputs, not proof that a deployed host is configured correctly. The actual service-manager, filesystem, descendant and crash-window tests are unrun/unimplemented. [Primary mechanics: Linux cgroup-v2 and systemd unit/exec/kill references in `evidence/external_sources.md`; falsifiers: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/07-assurance.md`, T01–T03/T12.]

## Bounds and overload

`Contract.Limits` defaults to eight worker slots per pool, 32 pending requests, 1 MiB each for retained pending requests and one request, 128 scopes, 32 levels of value nesting and 1,024 value items. Starting and retiring workers count against the slot limit. The host can supply validated per-runtime limits when it starts the supervisor. The model charges identifiers, scope/control fields and a value estimate. The production binding must independently check the encoded frame size. An understated caller byte claim never reduces the measured charge. Pending request count and bytes are separate ceilings. Object/cursor tables reject capacity before exposing new handles; they never evict live handles to make a result fit.

The finished profile also bounds workers, outstanding launch/cleanup tasks and debts, frame bytes, retained diagnostics, stream frames/bytes and callback registrations/invocations. Reaching a debt ceiling stops replenishment; it does not discard debt. Process replacement uses finite restart intensity and host-owned operational escalation, not an infinite retry loop. Stable metrics report counts/states and bounded categorical reasons, with request/handle IDs only in sampled/redacted diagnostics.

The declared first external profile has these additional fixed policy defaults. They specify unavailable effects; they are not claimed as active configuration in the skeleton. Exposing more knobs is not required for the first implementation.

| External resource / control | Initial bound and exhaustion behavior |
| --- | --- |
| Physical obligations across pool epochs | At most `Limits.max_workers`, including provisional/retiring launches. After a cohort reset, any unreconciled old intent holds the whole pool behind recovery; no overlapping fresh cohort starts. |
| Lifecycle control tasks | One outstanding launch/reclaim control operation per pool; no separate unbounded control queue. Existing finite intent/worker records supply pending work. |
| Guest objects, including cursors | 1,024 per worker, matching the current guest default; new result allocations fail atomically at capacity. |
| Encoded gRPC frame | 2 MiB maximum including the envelope; negotiated limit may be smaller. Decoded value limits remain independently enforced. No transparent spill. |
| Stream data window | At most 64 unconsumed events and 1 MiB encoded event payload per active attempt. Separate control allowance: 16 frames / 64 KiB. A producer exceeding either retires. |
| Callback registrations | At most 16 per scope, bounded further by the scope ceiling. Fn closure memory remains trusted host memory; this is a count bound. |
| Active callback jobs | At most one per active parent attempt and at most `Limits.max_workers` per pool; no callback wait queue. Excess invocation returns a bounded callback error. |
| Launch and handshake | One 10-second absolute control deadline from reservation to Ready; expiry retains debt and reclaims. |
| Scope cleanup / retirement | 5-second control deadline; service stop gives at most 1 second graceful termination before forced termination. No absence by the deadline means quarantine, never availability. |
| Automatic reclaim retries | At most three bounded attempts, with 1/2/4-second delays; thereafter retained quarantine with explicit operator retry. Retries target the exact old identity, never replay guest operations. |

The profile's initial guest execution is serial. A separate I/O/control loop must remain responsive while one execution thread invokes Python; no asyncio timeout is treated as stopping that thread. Control limits and the ability to retire a blocked guest are real conformance obligations. Metrics/exporters are host-owned and optional; this skeleton currently emits no runtime telemetry.

A bounded application queue is not a bound on a BEAM mailbox. This local API trusts its callers, and the host must bound concurrent producers through its existing request/job/task admission. Calls are synchronous; uncontrolled casts and arbitrary direct mailbox traffic are unsupported. Source defaults bound retained accepted state, not arbitrary memory supplied by hostile same-VM code. The integration qualification must load-test the actual producer ceiling and mailbox/encoding high-water marks. If a future remote ingress admits unbounded clients, that ingress owns a bounded network admission layer before the coordinator. No duplicate semaphore/permit service is added to conceal this trust boundary.
