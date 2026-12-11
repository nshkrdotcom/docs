# Instrumentation and debugging contract

Implement the event vocabulary, redaction and instance-owned diagnostic ring with the first vertical slice. Each later feature adds its boundary events in the same change as its implementation. Jarvis and Nook already have bounded trace code. Reuse its useful mechanics and the existing BEAM `:telemetry` library. Declare telemetry directly in packages that call its API. Use the private status/query surface to inspect diagnostics. The product needs no exporter, dashboard system, test-specific event bus or additional service.

## Event emission and correlation

Use fixed event names of the form `[:jarvis, :admission, :stop]` or `[:nook_desktop, :native_exchange, :stop]`. Emit at the runtime or host boundary executing the operation. The pure core continues to return decisions and reason codes as values. For timed operations emit start and exactly one stop or exception on an observed terminal path. A controlled rejection is a stop with a disposition. Record duration from the monotonic clock in native time units; consumers convert with `System.convert_time_unit/3`. Instantaneous transitions use a single event. Include wall time only for correlation, never as the source of elapsed duration.

Allocate one random, non-authorizing trace ID at ingress, one span ID per operation and an optional parent span ID. Include the live instance identity and boot ID. Carry these explicitly when passing work to another PID or crossing an adapter. Identify a resumed durable attempt by its non-secret work/job/attempt ID, then start a new span linked to that identity. A VM crash can leave a start without a terminal event. Recovery emits a new reconciliation event under its own boot with the durable disposition. Never manufacture a successful completion to close a missing span.

Publish an accepted or acknowledged outcome **after** Ecto confirms commit. A rollback emits a rejected outcome after rollback. A post-commit process death can lose telemetry. Receipts, operation rows, active attempts and guard state remain authoritative for settlement. Use an independent diagnostic correlation ID for native operations. Do not log signed frames, MACs, control challenges, session/lease handles or raw secrets.

## Events required by feature

In the table, a bare operation name denotes the start/stop/exception family. Names ending in transition, progress, drop or outcome denote one instantaneous event. Metadata values are closed enums or approved opaque non-authorizing IDs. Measurements are numeric.

| Boundary and event | Emit at | Measurements and decisions needed for diagnosis |
|---|---|---|
| Nook `native_exchange`, `interlock_transition` | Send/verify reply, watchdog or local stop | Duration, frame byte count, epoch, operation kind, state change, auth/protocol/timeout reason. Native stop immediately changes the tray indication independently of DB and BEAM availability. If the BEAM was absent, report the observed epoch change at reconnect and mark the interval unknown. |
| Jarvis `gate_transition`, `authority` | Ready/disarmed/maintenance transition, issue or reject capability, final disclosure decision | Gate and grant epochs, purpose, representation class, allow/deny and controlled reason. Count rejected reads separately from denied disclosures. |
| Nook `source_read`, `source_drop` | Before authorized I/O and on page, idle, explicit gap, pressure or source loss | Adapter kind, item/byte counts, remaining credit, known lost count or unknown-count flag, duration and coverage class. |
| Jarvis `admission` | Transaction boundary and return of authoritative receipt | Requested sequence range, batch and current frontier, fresh/reused/gap/retired counts, bytes, commit duration, rollback reason. Exact-range replay is observable independently of a new insert. |
| Jarvis `discovery_progress`, `work_attempt` | After scan transaction, on delivery, rescue and settlement | Wanted/scanned ordinals, stage, queue, work and attempt IDs, job attempt number, accepted/stale/retried/failed disposition, queue delay and duration where measurable. |
| Nook `tool_operation`, Jarvis `capacity_transition` | Reserve, launch, exit, cancel, reconcile | Bounded tool class, queue wait, bytes in/out, termination class, confirmed exit, occupied/quarantined capacity. Keep stdout, stderr and argv private. |
| Jarvis `context_progress`, `working_state_transition`, `memory_selection` | Measure new context, settle local cognition, select eligible significant changes | Range, coverage class, trigger, observed/interpreted cutoff, working revision identity, selected/skipped counts and reasons for stale returns. Keep window text, coordinates, key identity, images and model fields out of diagnostics. |
| Jarvis `projection`, `projection_progress` | Request/poll/read-back and local feed settlement | Engine class, generation, cut, number pending, remote outcome class and contiguous applied count. Distinguish timeout after send from confirmed rejection. |
| Jarvis `retrieval`, `completion`, `answer_outcome` | Candidate selection, issue local request, validate and recheck owner | Candidate counts by channel, dropped/unmapped counts, number and byte length of originals, latency, retry count, invalid-citation/epoch/evidence-only outcome. No question, completion, snippet or embedding. |
| Jarvis `action_transition`, Nook `effect` | Preview/approval, durable dispatch intent, OS call, verification | Operation ID, named action kind, previous/new phase, precondition mismatch, confirmed/failed/uncertain outcome and duration. Never emit nonce or target path. |
| Jarvis `maintenance_transition`, Nook `guard_write` | Fence, independent guard write/read-back, purge, verification, recovery | Operation ID, phase, counts by affected record class, confirmed/blocked reason, elapsed time. Old/new guard tokens and source identifiers stay out of telemetry. |
| Nook/Jarvis `component_transition` | Child DOWN, restart, readiness, backoff or shutdown | Component role, old/new availability, classified exit, restart count and backoff duration. Capture a boundary failure even when downstream I/O never starts. |

## Emission example

For a committed admission, record exactly one terminal event per facade invocation. Use these field names on the stop path. Values such as trace_id are freshly generated correlation identifiers, never actor handles. A replayed batch reports the replay disposition and zero new inserts. A rollback reports the frontier that remains durable. No uncommitted row counts may be presented as accepted.

```elixir
:telemetry.execute(
  [:jarvis, :admission, :stop],
  %{duration: elapsed_native, fresh_count: fresh, reused_count: reused},
  %{instance_id: instance_id, boot_id: boot_id, trace_id: trace_id,
    span_id: span_id, disposition: disposition, reason: reason}
)
```

The boundary helper validates keys/types and adds the operation-specific counts and frontier fields from the event table when known. Every start carries an operation identity and phase. A child span also carries parent_span_id. A controlled denial uses a fixed atom reason. A failure with no durable frontier omits it. Never emit a synthetic zero that would suggest an empty journal. Product code must report its outcome even when no telemetry handler is attached.

Record the oldest uncovered meaningful event age, measured lag, queue wait, model duration and start/end resource counters by stage. Measure provider cold load and model switch separately from inference. Bank generation readiness, applied cut, desired cut and eligible selection/byte totals travel independently of local working-state freshness. Report withheld native ranges, provisioned fidelity, vision sampling/age, expiry pressure and affected claim count without including content. The selected finite stability check consumes these same product events.

Record separate model slot waits for vision, durable interpretation, live overlay and each interactive pass. Track packet reuse, material overlay starts and end-to-end publication age under the original observation timestamp. For projection report received, pending, applied and locally filtered hits at the frozen cut, sealed partitions, concurrent-mode capability, and reason for fallback. For expiry report age versus projected byte-limit time, expiry floor, eligible anchor counts and restore exclusions without logging raw lineage coordinates.

## Bounded diagnostics and privacy

Preserve the existing 1,024-entry ring per instance with a boot-local sequence, overwrite count and bounded snapshot. The instance's diagnostics owner allocates unnamed ETS tables. Pass their handles through the instance context. Use the existing bounded slot/replacement approach for concurrent writers. Never send an event per observation into an unbounded logging-process mailbox. A local shared ring is sufficient for host and Jarvis under the paired host; independent Jarvis instances get their own. Generic Nook can own its own content-free status counters before a private instance exists. Late writes after owner death drop safely.

Use counters for accepted/replayed/rejected batches, gaps, lost items where known, stale results, query fallbacks, queue outcomes and dropped trace entries. Use fixed buckets for latency by stage, and gauges for current backlog, frontier differences and capacity. Retain only bounded categories (stage, operation, outcome, adapter class) as aggregate dimensions. Opaque trace/work IDs are for individual ring entries and must never become metric labels. Unknown fields are dropped at construction. Sample repetitive successes if needed in the ring; keep bounded counters and prioritize failures and state transitions. A ring snapshot states its sequence range and omissions.

Telemetry handlers run synchronously in the emitter. Keep the fast path to fixed fields and bounded local operations. Avoid network, database, console output and synchronous cross-process calls inside handlers. Keep each handler attach ID unique and detach it on owner teardown. Narrow OTP and library telemetry at the adapter boundary: Ecto query parameters, Req headers/bodies, Oban error details and exception terms may contain content. Construct sanitized product events from an allowlist; never forward wrapped raw exception metadata, stacktrace arguments or arbitrary dependency event maps. Disable sensitive upstream logs. A diagnostics failure cannot prevent a native disarm, commit or owner command.

## Deterministic assertions and first-failure diagnosis

Subscribe **before** invoking the feature. An ExUnit observer can attach to the specific event with a unique test reference, filter on instance plus operation and send only the selected fields to the test PID. Detach on exit. Capture causality with the command receipt, worker reply or monitor first; telemetry proves the boundary reported the right decision. Avoid global log capture/global level changes. For negative assertions settle the operation first, then inspect the authoritative state and the captured calls. No wall-clock wait to “see if” something happens.

| Symptom | First observations to compare | Feature-level assertion |
|---|---|---|
| Lost ACK or unexpected duplicate | Source page range → committed admission event → journal receipt and current frontier | Resend identical page. Assert same artifact, one durable advance, replay disposition, zero fresh inserts on the second call. |
| Focus changes but current work lags | Native range → measured context → wanted and interpreted cutoffs → route/capacity/attempt | With an authorized desktop-only page and controlled completion, assert the revision appears without a query or a Hindsight call. During a model outage assert newer measurement and pending interpretation. |
| A revoked extractor returned | Tool start under epoch E → grant change committed → attempt settlement under current epoch | Unblock the fake after revoke. Assert stale result reason, terminal attempt and no accepted artifact. |
| Question has no citations | Authorized scope/cut → candidates per channel → mapped originals → schema/ordinal validator → disclosure | Supply one unresolved hit and one known original. Assert the unmapped count, eligible evidence in the packet and the exact final citation or fallback reason. |
| Owner action may have executed twice | Dispatch intent and operation ID → native outcome → reconciliation | Fake an uncertain reply after dispatch. Assert one issued call, uncertain operation and no automatic second call. |
| Instance A appears in B’s diagnostics | Instance and boot IDs → ring range → Repo and queue binding | Trigger the same logical operation in two async-owned instances. Assert disjoint rows, events and metrics. |
| A private field appears in errors | Gate, persistence, external-error and rendering boundaries | Put a synthetic sentinel in input and a fake exception. Assert the known error code and allowlisted metadata keys at each exercised boundary, then inspect the bounded operation trace for disclosure. |

On an assertion timeout, report only the expected event/ref, actual lifecycle state, latest receipt/attempt phase and the last bounded sanitized entries for that instance. Read this on failure; successful cases do no trace export or artifact generation. A missing terminal event and a worker DOWN are separate facts. Tests assert effects, exact rows or returned evidence in addition to telemetry so a mistaken event cannot certify its own implementation.

## Additional lifecycle and semantic diagnostics

Emit controlled outcomes for origin restriction match (occurrence/range/interval, count only), origin missing or ambiguous, durable anchor admission and independent-support rejection, task-revision index constraint, candidate reconciliation (linked/unresolved/rejected), selection superseded/retracted, recall eligible/filtered/mixed-cut, segmented fanout covered/omitted, memory mode degraded, rolling expiry versus pause cap, and expiration-floor persisted/blocked, and rolling retirement record committed/blocked/reclaimed. Include opaque operation correlation, scope-local counts, ages and durations only; no content, raw input, source locator, selector value, credential, screenshot or model prompt enters diagnostics. Assert the public state and the corresponding sanitized event in the same deterministic case. Record actual Hindsight recall latency and held-out cognitive accuracy separately from successful protocol responses.

## Coverage and semantic-quality diagnostics

Emit bounded controlled counts for primary interpretation units sealed/processed/partial/pending/excluded/unavailable, represented and omitted members, oldest eligible pending age, measured and accepted-head lag, historical backfill and independent rederivation accepted/unsupported. Report discovery accounting separately from interpretation success. Report duplicate/complementary/distinct/unknown occurrence association counts, late effective replay and unresolved chronology counts; do not log event identities, source content or inferred text. For expiry and restore emit ordinary-reimport-retired, deliberate-reimport result, restore-overlap-paused, retired-prefix response, metadata logical/physical bytes, reclaimable estimates, reserve/cap pause, restrictive retention commit and validated/uncertain clock sample outcomes. Never put raw clock preview content, source keys or private IDs in general telemetry. Use existing operation correlation and owner-private status for authorized detail.

Record the controlled first-failure category in capability evaluation: acquisition, context construction, candidate selection, model reasoning or validation/reducer, plus separately demonstrated additional failures. Keep expected synthetic fixture evidence outside the model prompt. Count correct/incorrect/abstained and support-class violations separately. A structural success, healthy queue or accepted output is not an intelligence metric. For a failed interpretation inspect the authorized fixture at the relevant boundary rather than automatically changing the model. Add deterministic assertions for the new controlled events and the actual state changes, not telemetry alone.
