# Architecture contracts

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-43–49 · Foundation freeze](foundation-freeze.md)** · These commitments refine D-01, D-02, D-04 and D-35–42. The unary examples below describe the serial profile.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)

The numbered contracts define the component boundaries, authority model, configuration, execution semantics and distribution of Snakepit and SnakeBridge. The [configuration standard](configuration.md), [lifetime and compatibility contracts](evolution-contracts.md), [interface specification](interfaces.md) and [system diagrams](diagrams/01_system_overview.md) specify their application. The initial profile is a bounded serial execution model; additional profiles must satisfy the same authority invariants and declare their distinct guarantees.

## D-01. Three execution ports, one neutral model

An operation plus its requirements is the unit of execution. Only invoke/3 is mandatory. Resolve a service only for a service-backed deployment. See [execution profiles](20261219/execution.md). The worker, pool and gRPC constraints below apply when those profiles are selected.


`Core.Executor` resolves portable targets and carries local execution options. `Core.Service` is the local invocation/resource interface of an endpoint, pool or alternate selector. `Core.Binding` performs transport-specific connection, dispatch and disconnect. Core declares behaviours and pure validation/reducers; it performs no resolution, I/O or process management. Requests carry bounded values, Operation, scope, trace, attempt and remaining-duration budget; host-local requirements are not serialized as credentials. `Target.node` describes placement of the Elixir authority, not the guest's host. The initial Executor accepts local placement only.

Direct workers need no scheduler; a pool has no physical admission authority. Alternative languages and bindings implement the same neutral contract while negotiating their actual guarantees. Core remains independent of language semantics, process placement, discovery and cluster coordination. The [functional core](diagrams/12_functional_core.md) specifies the boundary; [distributed execution](future/05-distributed-execution.md) specifies the future placement contract.

**Anchors:** `snakepit/core/snakepit_core/lib/snakepit/core/{executor,service,binding,request,target,attempt,outcome,value}.ex`; `snakepit/guides/execution.md`.

## D-02. Shared components and independent composition roots

Direct and Full share one [package graph](diagrams/02_source_graph.md). Direct composes the worker and process adapter. Full adds managed placement and scheduling. Jobs remains independently selectable. Generated clients depend on Runtime and Core. Environment preparation, observation and compilation run explicitly.

ABI, telemetry, authorization, scheduling and resource contracts belong to their designated components. The ABI and environment evidence cross dependency boundaries as data. Source and installed dependencies preserve application identities. Tooling roots and integration fixtures stay outside product closures. The guest Python wheel/sdist is not an OTP app.

**Anchors:** [Source graph](diagrams/02_source_graph.md); the library `mix.exs` files; Bridge `tools/*/mix.exs`.

## D-03. Centralized explicit configuration

Both products use the same explicit, centralized configuration convention in [Configuration standard](configuration.md). Each setting has one owning definition and default, a validation and resolution boundary, and documented precedence/lifetime. Startup resolves an immutable per-instance configuration; invocation and build inputs resolve at their own boundaries. Centralization is about policy and discoverability, not a shared process or global mutable store. No product-specific OS variable is necessary or consulted to select a topology, provider, remote endpoint, credentials, generation options, build dependency or fixture. Explicit function arguments and startup options are preferred. Use host `config/runtime.exs` and OTP application configuration only for actual host-global dependency policy (e.g. gRPC maximum message length). Do not replace OS globals with hidden Application environment reads in library components. Mix/Hex conventions remain their own tooling; `PATH`, `HOME`, `TMPDIR` are ordinary OS conventions. A resolved interpreter may be explicitly selected by executable name and resolved via PATH. It must never be silently discovered as a fallback.

`Env.Resolution` carries an executable, evidence and child-only environment overrides. Use absolute interpreter resolution and installed guest entry points rather than virtualenv activation. For uninstalled bundled assets the launcher supplies its own restricted child `PYTHONPATH`; do not merge arbitrary caller-provided Python paths. GPU/external library settings or a Systemd EnvironmentFile are explicit workload configuration, not Pit control configuration. Credential file paths are passed as options; secrets do not enter manifests or diagnostics. The test fixture Config file is trusted executable Elixir configuration, loaded in an isolated copy; it is not a new ambient runtime control plane.

**Anchors:** both `guides/configuration.md`; Bridge `tools/snakebridge_env/lib/snake_bridge/env.ex`, `apps/snakebridge/lib/snake_bridge/launch.ex`, `scripts/check_runtime.sh`.

## D-04. Fixed source graph; explicit publication adaptation

Pit owns neutral Core values and serial PG2 guest framing. PA1 is the future authority design. The [wire contract](diagrams/10_wire_and_compatibility.md) distinguishes the serial frame from the future standalone attached gRPC protocol-1 JSON/protobuf channel (outside active QC). A unified carrier is a design goal and must be independently qualified. Pit gRPC owns its protobuf projections.

Pit owns neutral modules and serial PG2 definitions. Its future standalone gRPC extension owns its Protobuf definitions; proposed concurrent transports are separate contracts. Bridge owns language guests and language bindings. Runtime depends on `snakepit_core` in both source and packaged forms. Shared sources and assets always stay with their canonical application.

See the [source graph](diagrams/02_source_graph.md) and [release boundary](20261219/direct.md). Independently deployed guests are prepared from the Pit wire SDK, Bridge handler and reviewed workload.

**Anchors** · Bridge `scripts/prepare-linked.sh`, `integration/consumer` and `integration/runtime`.

## D-05. Runtime identity and supervision follow authority

Host explicitly supervises `Snakepit.Runtime`. Defaults are convenience names only. An isolated runtime supplies `name:`, `registry:` and `authority_id:`; `%Snakepit.Runtime.Ref{authority_id, registry}` contains no stale supervisor PID. Registry starts before Runtime.Children under `rest_for_one`; Children uses `{:via, Registry, {registry, :runtime_children}}`. Endpoint/owned pairs and pools are sibling children under `one_for_one`; an owned endpoint and custodian have a `one_for_all` supervision relationship. Each effect-local task supervisor follows its owning coordinator. A pool restart cannot invalidate a healthy worker's resource identity by itself. There is no process per scope, reference, generated binding or observation.

`SnakeBridge.Context.executor_options` carries local resolver options, forwarded to the Executor on invocation and resource paths. The standard resolver uses `runtime:` to resolve the current named Registry. Pool forwards through its own configured resolver and original caller identity. The default runtime name is not a global authority discovery mechanism; portable IDs are not converted into dynamic atoms. Multiple local authorities require explicit routing, not implicit distributed placement.

Restart-stable logical resolution is not recovery of a physical execution incarnation. The endpoint must acquire new, positively authorized admission; a process restart cannot forget an unsafe-incarnation restriction. The guest/session fence must enforce that restriction across host restarts, and owned custody must preserve obligations across the supervision tree. A controlled handoff of a clean incarnation and recovery with independently established quiescence are legitimate alternatives to replacement (D-07); old scopes do not revive merely because the process survives.

**Anchors:** Pit `core/snakepit/lib/snakepit/{runtime,executor}.ex`, `core/snakepit/lib/snakepit.ex`; Bridge `core/snakebridge_runtime/lib/snake_bridge/{context,runtime}.ex`.

## D-06. Eligibility is derived; the selected backend owns final admission

`Core.Eligibility` separates lifecycle phase, transport state, readiness, admission, worker/authority/incarnation/session identity, sequence, capability facts, labels, profile, resource facts, environment claims and unresolved cleanup diagnostics. A point-in-time `describe` may show `:busy`; structural notifications deliberately omit per-request busy transitions. A snapshot is not a reservation. Core `Requirements` validates bounded, neutral conjunctions of exact/nested facts, optional profile and approved fences. It does not implement Python package semantics. An empty approved-fence set matches nothing; nil is absence of that requirement.

`Service.describe/1`, `subscribe/2`, `unsubscribe/2` and corresponding Executor `/2`, `/3`, `/3` operations are optional extensions, not new obligations of every direct Service. Subscribe returns token, source PID and initial descriptor. The Endpoint monitors subscribers; Pool tracks source monitor and token, invalidates on source death, and schedules bounded resubscription while members are absent. In source, `:snakepit_eligibility` includes token and descriptor; token/source identity fences replacement, sequence orders observations within an epoch. An epoch is opaque, not a sortable time. Structural transition rate avoids a per-call acknowledgement protocol. No reservation-offer RPC and no credit/ack protocol.

Pool filters unscoped candidates by suitability and locally accounted reservations. Its pure `Policy.select/4` ranks the filtered list; Model checks the result against that list and affinity. It need not know the requirement format beyond filtering. If a custom executor lacks observation ports, the initial design supports the direct selection path for jobs without requirements; a requirement cannot be satisfied by missing facts. Endpoint checks current capabilities and requirements even after selection. Queue/active/deadline limits remain explicit. Default membership disjoint across pools within one configured topology; explicit `allow_shared_workers: true` opts in to contention. Scoped operations route to their original member and are not moved on selection failure.

Reselection: only a matching `:rejected` result proving non-dispatch, for an ordinary **unscoped invoke**, with reason in `busy`, `worker_busy`, `draining`, `quarantined`, `target_unavailable`, `session_lost`, and time/caller remaining. Exclude tried targets, retain original request and attempt correlation and budget, never retry completed or unknown outcomes. Scope-open reselection is not allowed by this contract (its public result shape cannot always prove creation did not occur). Additional retry/circuit policies must preserve this boundary.

Selection derives structural operation capability requirements from the actual Request, not only caller-supplied hints. Missing capability evidence means unsupported for negotiated remote profiles; explicitly selected trusted local custom bindings may have narrower contracts. Reselect only documented, positively non-dispatched routing mismatches, never invalid requests, scoped work, or unknown execution. Maintain one queue/reservation accounting invariant, one physical attempt owner, and no new scheduler.

**Anchors:** Pit Core `eligibility.ex`, `requirements.ex`, `service.ex`, `executor.ex`; `core/snakepit_pool/lib/snakepit/{pool.ex,pool/model.ex}`; `core/snakepit/lib/snakepit/worker/endpoint.ex`.

## D-07. Session loss, settlement, cleanup and readiness are independent

The future standalone gRPC extension carries protocol and session identity on the wire. The local Binding hello exposes worker, incarnation, capabilities and, for session-bearing bindings, session ID, binding reference, event source and protocol version. Session notifies its connecting owner with `{:snakepit_binding_event, ref, {:session_lost, fence}}`; Endpoint validates current ref and worker/incarnation/session fields, and monitors the current event source. A valid peer session-loss rejection also marks the session lost. This does not require new protobuf fields. Ignore stale events. A healthy direct custom binding without a network session does not claim gRPC semantics.

Idle loss withdraws readiness and revokes local scope routes. Attached endpoints never claim remote cleanup or kill authority. Active loss marks transport unavailable and settles active work separately: a matching completed result remains completed, but a live handle may no longer be usable. A confirmed scope-open whose session is lost must not publish a usable scope. Unknown execution or post-dispatch cleanup failure quarantines the incarnation. After unresolved uncertainty, replacement with a verified fresh incarnation is the default. Same-incarnation recovery is permitted only through a positively established recovery contract (including fencing, quiescence, resolved cleanup and authorization), never by a new Hello or lease expiry alone. Clean voluntary handoff is a simpler supported alternative where evidence is sufficient. Fresh connection advances authority epoch; old scope/handle tokens are revoked. See [Lifetime and compatibility contracts](evolution-contracts.md#1-incarnation-recovery-and-handoff). Owned retirement is allowed only under valid custody authority. Session loss is not evidence of guest cessation, lease cleanup, finalizer success or physical capacity reclamation.

Healthy pre-dispatch explicit close rejection retains the scope and owner; successful close removes it. Ownerless cleanup is a distinct obligation. Post-dispatch failure, unknown cleanup or failed finalizer keeps the whole-incarnation safety boundary until positively resolved. Cleanup history is monotonic; a later successful recovery does not erase prior failure. Arbitrary user finalizers are never implicitly replayed by default. Bounded explicitly retry-safe cleanup may be retried by the existing cleanup owner; eligibility requires positive resolution, not a second successful RPC alone. Use bounded `cleanup_status` and `unresolved_cleanup_count` diagnostics, not a per-resource mirror; a count is known obligations, not a census of guest objects. Guest remains sole object authority. Resource release and close ignore ordinary deployment suitability requirements; they still obey admission, scope and security fences.

Capability schema `snakepit.future/1` uses a bounded map: `operations` keyed by exact namespace, `guarantees`, namespaced `extensions`, `trust_profile`, `claims` and any limits. Pit does not interpret Python awaitable or cursor semantics. The initial guest advertises `snakebridge.python/2`, not an unversioned namespace, and `snakepit.resource` only when authorized. Versioned operation availability is enforced by Endpoint before dispatch. Existing unversioned custom binding facts remain an explicitly limited source seam; do not infer unsupported capabilities. Frame protocol, body contract, capability schema, operation namespace version, and generated ABI are distinct. PG2 Hello validates the selected deployment and negotiates the guest session.

Warmup is an optional configured ordinary Operation with a finite budget, admitted through Endpoint's attempt machinery in an administrative phase. Configured warmup is required for workload readiness in the initial profile. It may establish guest-incarnation-owned state; no invented caller scope or handle export. Failure keeps the endpoint unavailable; uncertainty follows quarantine rules. No second initialization scheduler.

Physical settlement, resource publication, caller delivery and cleanup are separate facts. Resource creation/publication has a stable operation identity allocated before dispatch and correlated to original owner and target/session; no inaccessible committed resource may silently remain live after delivery is abandoned. Default: retire the affected session when publication is unresolved, with existing guest/containment rules; do not retire all workers or manufacture non-dispatch. A resource-only delivery/abandonment fence is sufficient; no generic result-ack protocol or durable job ledger. Preserve identities and ownership boundaries so a later durable acceptance or owner-correlated recovery mechanism can be added without changing ordinary invocation meaning.

Independently version the frame/body, capability and semantic contracts where their compatibility differs. Negotiate explicitly supported combinations before readiness; exact tested combinations are sufficient initially, not package-version equality. Closed authority-bearing shapes reject extra fields, duplicates, unknown extensions and invalid correlation consistently in both languages. Specify tagged value domains, bounded structural integers, digit/depth/frame limits and a canonical encoding where bytes matter. A malformed terminal after possible dispatch remains unknown. The shared cross-language fixtures are release gates, not a second protocol implementation. See [Lifetime and compatibility contracts](evolution-contracts.md#4-contract-evolution-and-wire-compatibility).

**Anchors:** Pit `extensions/snakepit_grpc/lib/snakepit/grpc/{session,binding,codec}.ex`, Worker `endpoint.ex`; Pit guest SDK, guest `guest.py`.

## D-08. Drain and membership changes preserve resource routes

Endpoint owns drain transitions. `drain/2` accepts `scope_policy: :wait | :close_scopes | :invalidate` and finite `timeout_ms`; a successful call acknowledges initiation, not retirement. `:wait` permits existing scoped work and cleanup, but rejects new scope/unscoped work. `:close_scopes` completes admitted work, closes existing scopes and refuses new workload; `:invalidate` revokes local routes and records unresolved obligations. The deadline escalates toward invalidation without asserting cessation of active work. Pool's `exclude_member/2` removes a member from new unscoped/scope selection but keeps existing affinity routes; physical removal is a distinct subsequent operation once obligations are resolved. The initial design does not claim fully dynamic topology or autoscaling.

Operational commands are explicit instance-scoped actions, not hidden durable desired policy. Restart resets volatile exclusions/drain commands; host-declared topology/persistent withdrawal is reapplied before admission. A pending retirement/custody obligation is never reset with volatile commands. Planned retirement first withdraws admission and resolves or explicitly invalidates scoped work, then invokes authorized custody; sudden provider loss follows uncertainty rules. A later graceful rolling-update policy is built above these existing owners, not through a bypass.

**Anchors:** Worker `endpoint.ex` (`handle_call(:drain,...)`, `advance_drain/1`); Pool `pool.ex`, `pool/model.ex`; Pit `snakepit.ex` management facade.

## D-09. Owned custody requires positive containment and exclusive authority

The provider interface durably and atomically publishes a complete versioned immutable intent before launch; inspect/reclaim refer to the original containment, not a recycled PID or the current desired config. Store the original manager domain, resolved containment identifier and identity-algorithm version, schema/version, and launch proof reference sufficient to reconcile without recomputing identity from current defaults. Separate minimal recoverable custody data from workload-specific payload; no secret material in diagnostics. Records survive until positive retirement; bound inventory by retiring only resolved records, never evicting unresolved obligations. `:absent`/`:gone` prove no owned physical capacity remains. A missing launch receipt is not absence. Reconcile declared lifecycle stores before new children, even if the desired worker list is empty. Store declarations persist until obligations are positively retired. Failed connection/start preserves the established custodian and durable obligations. `inventory/1` is optional, bounded and read-only. Ordinary shutdown makes bounded reclamation attempts only with valid custody authority.

**Current source:** the generated serial path uses explicit `snakepit_sub` (Linked, original VM witness) or `snakepit_sub_ind` (Independent, private original intent, local/agent route). Linked requires no durable intent; Independent persists exact START bytes and claims before prepare. Cleanup must match requested containment (Linux process group or Windows Job in the linked adapter), without claiming escaped descendants. See [custody](diagrams/09_owned_custody.md).

**Retained alternative provider design:** Systemd system-manager (254+, unified cgroup v2, permissions and supported account) is a possible concrete owned provider, not present in the current source. It verifies unit identity, controller jobs and cgroup population/absence under stated assumptions. Manager-domain unit identity hashes `{store_namespace, intent.id}`; namespace defaults to expanded recovery directory or explicit stable name. Config rejects duplicate declared store locations/namespaces in the local topology. Operators must ensure distinct stores across concurrent deployments do not address the same manager namespace. Use consistent canonical directory identity; a path string alone does not resolve symlink aliases or fence another operator.

In that alternative design, on Linux the Runtime would acquire two kernel-held abstract Unix socket addresses before reconciliation, one for the directory device/inode and one for the manager namespace. Every cooperating controller of a system manager must share its network namespace. Runtime ownership retains the sockets across child restarts. A configured authority predicate can further withdraw permission. Before mutating the manager the provider durably records an outstanding command, and retires its marker after the manager acknowledges success. Same-boot ambiguity blocks replacement. After a boot change the provider can discard the old command marker and must still reconcile the original containment intent.

The alternative Systemd design would allow explicitly supported local manager configuration or external attachment; prerequisite checks are not containment proof. The current cross-platform local development path instead uses Sub Direct. User-manager support or another owned provider is allowed only with equivalent containment, recoverability and limits. A best-effort POSIX process group cannot establish arbitrary-tree reclamation (escaped descendants and PID reuse). Sub group containment has its own explicit pidfd/empty-group evidence and scope; it does not claim arbitrary escaped descendants. Temporary developer launchers may offer best-effort process cleanup outside owned custody.

Owned readiness must bind authenticated executing peer identity to the particular verified launch/containment receipt under a stated trust model. A separately configured address, a valid shared credential, a matching logical worker name or the existence of a unit is insufficient. Fresh launch-scoped authentication and verification of its provisioning/containment relationship is the initial route; provider/binding implementations may provide equivalent positive evidence. Reclamation must target that same custody identity. Version record formats independently of product release numbers. Compatible release updates retain reader support and original identity; unknown/incompatible records block unsafe mutations and remain inspectable/preserved for authorized recovery. Explicit pinned compatibility or case-specific migrations may later be supported after qualification; no hard-update requirement for compatible changes, no unimplemented migration framework. See [Lifetime and compatibility contracts](evolution-contracts.md#3-durable-custody-and-upgrade).

**Current anchors:** Pit `core/snakepit/lib/snakepit/{custody,worker/guest}.ex`, `extensions/snakepit_sub/lib/snakepit/sub/binding.ex`, `extensions/snakepit_sub_ind/lib/snakepit/{sub/independent,intent}.ex`; `guides/custody_port.md`. Generic lifecycle seam: `core/snakepit_runtime/lib/snakepit/worker/{lifecycle,owned,recovery}.ex`. Systemd-specific mechanisms are design-only.

## D-10. Environment intent, evidence and approval are distinct

Env is independent of Runtime, Compiler and Pit. `Env.Spec` records explicit provider/interpreter intent and package/lock declarations. `Env.Resolution` contains local executable and child-only overrides plus `Env.Evidence`. Existing, uv and venv providers expose resolution and explicit preparation plans. Resolving an existing interpreter or computing a plan does not install packages. Preparation execution, lock resolution, diagnosis and hardware/wheel policy are implementation-phase capabilities. No silent fallback or package repair on compile/boot.

Recorded observation provenance describes what was observed. A portable evidence record can include operator attestation, but does not itself prove deployment compatibility. Generated calls carry per-operation `operation_id` and callable `interface_id` contracts on `Core.Invocation.ref` and then `Core.Operation.ref` independently of `generation_id`, wrapper spelling and sibling exports. Host policy calls `Env.Compatibility.approve/5` for a deployment, current authority (`authority_id` and `authority_epoch` for a service, or full worker fence for a worker) and a verified map from each exact operation/interface pair to its binding ID using host-supplied evidence. At dispatch, executors and worker `admission_policy` callbacks pass current `Core.Admission.Evidence` and `Grant` to `Core.Admission.check/5`. Peer capability advertisements confer no rights, external isolation requirements reject embedded execution, and missing or stale grants reject before dispatch. Do not bake `generation_id`, observed platform, Python patch version, GPU or mutable deployment labels into generated call sites.

Wrappers submit a bounded invocation. The selected host definition constructs a native dispatch and checks its result. Endpoint verifies support before effects. Neutral host constraints remain local; direct remote clients still encounter guest authorization. No Python package-version evaluation inside Core, no provider struct in authority definitions, and no Runtime dependency on Env. Compiler validates recorded observation data without importing effectful providers.

Resolution, installed package/import evidence and approval are distinct. Declared environment inputs determine the actual imported guest/observer code; verify against shadowing and package evidence rather than claiming approval from interpreter path. Support reproducible pinned and explicitly approved alternatives. Initial compatibility approvals are immutable host-policy snapshots for a deployment, exact operation/interface pairs and current authority; replacing policy/evidence or requiring revocation entails withdrawing affected admission and supplying refreshed approvals, not mutating a stale Context invisibly. Live revocation can later extend host policy without giving Core Python semantics.

**Anchors:** Bridge `tools/snakebridge_env/lib/snake_bridge/env.ex`, `env/providers.ex`; Runtime `context.ex`, `runtime.ex`, `python.ex`; Compiler `compiler/environment.ex`.

## D-11. Guest trust and extension seam, not a second execution authority

The Pit binding owns authentication, bounded framing and negotiated session admission; `Guest.execute` owns serial semantic preflight, resource authority, outcome construction and handle publication. `GuestRouter` authorizes exact versioned namespaces before reflective lookup/import. `GuestAdapter` in `router.py` exposes `namespaces`, `prepare(name, payload)`, and `invoke(prepared)`; application routes are explicit `app.*` versioned namespaces and duplicates are rejected. Adapter code is trusted deployment code, not an adversarial sandbox. The minimal seam has no independent session/handle table, attempt settlement, or guest-wide cleanup. Adapter initialization/lifecycle can be extended inside this boundary.

Default `contract_bound` permits approved Python exports only. Separate `trusted_dynamic` enables raw reflection for trusted callers. Scope controls require independent authority. `constrained_service` disables reflective and generic resource operations by default, exposes only declared named operations and strict copied results; it does not provide arbitrary handles. Generic allowlists cannot sandbox Python reflection. Any future constrained handle support needs explicit per-handle operation and lifetime authorization. Resource control requests validate request/payload scope consistency (creation proposes a new scope, not an already bound scope). A BEAM PID is never a remote credential.

**Anchors:** Bridge `python/src/snakebridge_guest/{guest,router}.py`; Pit guest SDK; Pit `grpc_protocol.md`.

## D-12. Python results, activities and cursor publication

The neutral tagged-value system remains bounded and distinguishes text/bytes/maps/extensions/handles. Context controls result policy without stealing keys from Python kwargs. `:copy` recursively copies known values and exports opaque leaves only in an authorized scope. `:strict_copy` refuses opaque leaves, no handle export. `:ref` exports root value as a scoped reference. Explicit materialization requests a copied snapshot of a handle, does not release it, and preserves normal bounds. Python omission is absent input, not `None`. Cursor control envelopes remain control data, not opaque root references.

Initial managed activity policy is synchronous, with explicit refusal of unsupported awaitables, async generators/iterators, futures and other identifiable activity objects, including nested results and sync callables returning them. Close newly created coroutine objects only when ownership/safety is established; report a completed semantic failure, not undone effects. No automatic cancellation of externally owned activity. Arbitrary trusted Python may start unmanaged work that cannot be detected; the managed profile does not promise global quiescence for arbitrary native/user code. Async activity ownership, cancellation and quiescence are explicit extension contracts, distinct from concurrent physical admission.

Cursor advancement is irreversible. Guest records an advanced cursor in its current transaction; a failure in semantic encoding, bounded Value validation or final whole-frame encoding invalidates that cursor and discards staged result handles. Return `cursor_item_encoding_failed` with `advanced`, `cursor_invalidated` and cleanup status when the terminal error can be encoded; guest retains failed cleanup truth. Exhaustion is distinct from iterator exceptions and post-advance encoding failure. Actual response delivery after commit is outside the transaction: loss of a terminal reply remains unknown, never replay `next`. A failed/hung cleanup follows incarnation-level uncertainty/quarantine. No automatic push-stream or callback machinery.

Faithful supported Python semantics are a design requirement: neutral maps are unordered; Python dictionaries preserve insertion order and supported key semantics via an explicit ordered Python representation, and kwargs use ordered unique string-name pairs. Ordinary Elixir map input is a documented unordered convenience, never represented as if it had caller insertion order; use an ordered input where order matters. Preserve omission versus None, type distinctions, numeric precision within declared bounds, copied-value versus reference identity, aliasing limits and native descriptor behavior; reject unsupported shapes rather than silently coercing. Managed cursors cannot be advanced or passed through unrestricted reflective paths as if still managed. Use distinct raw trusted references/explicit relinquishment for arbitrary FFI, with the loss of managed guarantees stated. A failed finalizer revokes use and retains unresolved cleanup. Retry arbitrary code only under an explicit, applicable retry-safety contract; no automatic replay after ambiguous cleanup. Differential testing against native Python and representative real libraries is required; exact comparison except where domain-specific numerical tolerances are explicitly justified.

**Anchors:** Runtime `context.ex`, `runtime.ex`, `python.ex`, guest `guest.py`, `values.py`; Pit guest SDK.

## D-13. Pure compilation, explicit acquisition and non-circular identity

Observer runs bounded subprocess acquisition; `SnakeBridge.Build` performs filesystem orchestration in Observer, not composition. Compiler consumes recorded normalized observations, never imports Python, reads files or discovers host modules. Preserve descriptor kind (including native method descriptors), signature alternatives, provenance, activity/effects/resources, omissions/defaults and unavailable symbols. Observation schemas `/1` and `/2` are supported by normalization; failed observations become facts with missing/import/inspection availability and unknown shape. Signature evidence and runtime availability are not interchangeable. Default strict required selection; optional missing symbols can be omitted explicitly, stub-only symbols require explicit `:allow_unverified`. The initial design supports `:strict | :omit` missing policies, not diagnostic stub emission. Rich stub/documentation acquisition and convenience generation remain within this design but are implementation work.

`Compiler.plan/3` (default options make `/2` callable) owns selected bindings, names, arities, paths and exports. Options specify generated namespace, supplied reserved modules, missing/stub policy, input identity. Reject framework prefixes, supplied host module names, reserved metadata names and duplicates/path collisions. Host inventories are supplied explicitly, not discovered by pure Compiler. Fixed Python wrappers take context and individual values. The ABI 2 container forms use context, positionals, kwargs and optional receiver (`/3` or `/4`). Dynamic calls pass explicit ABI too. Runtime rejects unsupported ABI before dispatch. Required semantic operation facts flow through lowering and the selected backend; immutable generated IDs do not freeze deployment policy.

Generation identity uses explicit `snakebridge.compiler/4`, `snakebridge.abi/2`, explicit Plan encoding `snakebridge.plan.etf/2`, the semantic digest of selected Python call contracts, not an owning app's name/version or emitted source bytes containing their own ID. Emitter embeds ID; `SnakeBridge.Build` writes new output files and commits `snakebridge.generation/2` manifest last. Manifest records compiler/ABI, plan encoding, generation/plan/options/input digests, namespace, observation environment and file/module/export hashes/inventory. Availability policy participates in options/plan digest. `verify` checks manifest and file set/hashes; `verify_reproducibility/4` re-plans and compares identity/output offline. Separate native export comparison validates compiled outputs when executed. No mutable current pointer, writer-lock recovery, implicit install, compile-time generation or hidden module scanning.

Distinguish the semantic plan/ABI, immutable generated artifact identity, recorded observation provenance, and deployment compatibility approval. Document canonical field encoding, order, normalization and digest version; meaningful provenance can change artifact identity without invalidating structurally compatible wrappers. Explicitly separate integrity verification, offline reproducibility, native export/ABI compatibility and origin/authorization. Verify expected manifest schema, identity relationships, file set and digests; do not call untrusted self-consistent bytes attested. Semantic ABI stability across regeneration/upgrades is demonstrated through compatibility tests; no package-version equality or absolute source path in the semantic contract. Observer is the sole acquisition/build owner, including task and Python assets.

**Anchors:** Compiler `compiler.ex`, `compiler/observation.ex`, `compiler/environment.ex`; Observer `build.ex`, `observer.ex`, `priv/python/snakebridge_observe`; Runtime `runtime.ex`.

## D-14. Standard observability, no additional scheduling process

Core, Worker and Pool have no third-party dependencies. Inject optional `telemetry_sink` (event, measurements, metadata) into Worker/Lifecycle and Pool; default composition uses ordinary synchronous `:telemetry.execute/3` and declares dependency directly. Failure isolation guards arbitrary callback exceptions/throws/exits; a handler must be fast and nonblocking and must not grant admission or own correctness. A handler that blocks or kills the process remains a host integration risk; callbacks are not a sandbox. Preserve causal context and paired span semantics when implementing instrumentation; do not add a lossy default reporter GenServer or assume existing events constitute full span coverage. Exporters and dashboards remain ordinary integrations.

Preserve fresh invocation/selection spans under a reused parent trace; trace IDs are never authority or deduplication keys. Bound diagnostic disclosure by trust profile; named services emit stable safe errors, trusted debug detail is explicit and bounded. Status/crash formatting and telemetry must not expose credentials, arbitrary foreign repr or raw payloads. Reserve sufficient control-plane progress for lease/cleanup under bounded ingress; queue limits do not bound all BEAM mailbox messages.

**Anchors:** Pit `core/snakepit/lib/snakepit/worker/observation.ex`, `core/snakepit_pool/lib/snakepit/pool/observation.ex`, composition `runtime.ex`, `mix.exs`.

## D-15. Initial execution profile and extension boundaries

One BEAM node initially resolves authority. Networked guests are first-class; distributed BEAM ownership is not implemented by the optional node field. Duration budgets cross hosts, not absolute monotonic timestamps. Trace/request/attempt/session/authority epoch/incarnation/scope identities serve separate purposes. Traces do not authenticate, deduplicate or authorize retries. Future placement-aware executors must establish owner sessions, fencing, routing and failure semantics without weakening these guarantees. Transport and Python semantic extensions need their own negotiated profile. Durable acceptance and granular publication recovery, positively verified same-incarnation recovery beyond clean handoff, compatible mixed-version deployment and case-specific record migrations, callback reentrancy, push streams, shared-memory/GPU exporter lifetimes, concurrent or embedded execution are conditional extension profiles. They are legitimate architectural destinations, not automatic guarantees or dummy config options. Ordinary compatible upgrades and safe alternatives that can already be implemented without speculative machinery should be supported. [Lifetime and compatibility contracts](evolution-contracts.md) distinguishes current defaults from prerequisites for wider support.

## D-16. Industrialize foreign integration without imposing universal machinery

The product objective is to make the marginal cost of integrating a new foreign library fall through shared tooling and qualified execution profiles. See [ecosystem vision](vision.md). SnakeBridge owns per-language evidence, callable semantics, pure planning, generated interfaces and artifacts. Snakepit owns the common execution contract and independently selectable backend facilities. Hosts own application policy and execution authorization. A new frontend must not introduce its language semantics into neutral Core, and a copied operation must not acquire synthetic worker state merely to conform to the common invocation contract.

Integrations are bounded, reviewed semantic surfaces, not promises to wrap an entire ecosystem. Preserve honest exclusions and separate observed, emitted, compiled and qualified coverage. Reuse adapters and conformance cases; keep domain-specific ownership and policy in explicit facades or hosts. Ordinary compilation and invocation must remain free of discovery and generation side effects. The canonical package ownership rule and independent operation, interface, generation, artifact and deployment identities apply to third-party integrations as well as built-in examples.

Use measured marginal effort and representative native differential tests to justify expansion. No requirement for a central registry, runtime compiler, universal object model or new dependency on every backend. The existing narrow release gates are unchanged; broader ecosystem claims need their own evidence.

**Anchors:** [Generation](20261219/generation.md), [Execution](20261219/execution.md), [Direct release boundary](20261219/direct.md), [Ecosystem qualification](qualification.md#x--ecosystem-scale-and-integration-economics).

## D-17. One canonical semantic operation IR and reviewed plan

Emit selected validated IR projections directly; do not reconstruct selections from observations during emission. Semantic contract, frontend lowering, public surface and evidence are distinct. Keep the compiler pure. See [foundations](20261219/foundations.md#1-compiler-a-reviewed-plan-is-the-authority).

## D-18. Operation-bound admission and explicit trust profiles

Generated invocations carry one semantic pair through selection and into the concrete operation. A current grant binds the exact request, authority, selected implementation binding and deployment; the backend verifies dispatch correspondence and resource authority. Host-selected contract-bound, trusted dynamic and scoped control policies cannot be switched by caller omission. Compatibility evidence is not permission. See [foundations](20261219/foundations.md#2-execution-identity-is-not-authorization).

## D-19. Backend-neutral resource authority and lifetime domains

Worker incarnation is one lifetime-domain mapping, not the resource model. Separate portable inert references from native-local resources; explicitly fence ownership, affinity and release. Cross-domain use requires a separate contract. See [foundations](20261219/foundations.md#3-resources-and-representation).

## D-20. Semantic types are independent of representation

Copied Value is a bounded control-plane model. Bulk transfer, device buffers and local native terms require separately selected format, synchronization, locality, ownership and release guarantees. No implicit copy or migration. See [foundations](20261219/foundations.md#3-resources-and-representation).

## D-21. Explicit language frontend and lowering extension contracts

Trusted build adapters supply evidence and validated lowering/native emission; common planning owns review, identity and collision checks. Runtime uses explicit host-selected ABI adapters. No language-specific Core dependency or dynamic plugin discovery. See [foundations](20261219/foundations.md#identity-and-extension).

## D-22. Canonical library, projection and interface identity

Origin, upstream item, explicit semantic projection and callable interface and ABI-specific binding are separate from public spelling, generation and artifact. Support membership of exact operation/interface pairs. Unresolved origins remain local development evidence. See [foundations](20261219/foundations.md#identity-and-extension).

## D-23. Independently composable generated integration packages

Generated surfaces depend on canonical shared runtime contracts; build tools and native artifacts have separate closures. Explicit namespace ownership, provenance and coexistence precede publication. Full convenience composition is not the minimum dependency. See [foundations](20261219/foundations.md#5-ecosystem-distribution-and-contributions).

## D-24. Shared causality across distinct execution lifecycles

Unary, resource, stream and durable contracts share semantic identity, authority and causal distinctions, not one state machine. Durable acceptance and dispatch authorization are independent; current trusted-dynamic job storage refuses referenced calls. See [foundations](20261219/foundations.md#4-lifecycle-and-requirements).

## D-25. Composable requirements and capacity guarantees

Hard constraints combine by conjunction; conflicts refuse rather than overwrite. Advisory availability, compatibility and policy do not reserve capacity. The chosen backend owns physical admission. See [foundations](20261219/foundations.md#4-lifecycle-and-requirements).

## D-26. Reusable integration recipes and semantic upgrades

Version-scoped recipes are review inputs, not authority. Distinguish common semantic mappings, domain facades, qualification evidence and artifact approval. Compare semantic/public changes separately from documentation and build changes. Measure marginal integration effort. See [foundations](20261219/foundations.md#5-ecosystem-distribution-and-contributions).

## Implementation boundaries · D-27 through D-34

The [decision rationale and qualification criteria](boundaries.md) apply to Direct and Full.

| Decision | Commitment |
|---|---|
| [D-27](native-rust.md) | Native libraries remain usable independently of deployment adapters. |
| D-28 | Supply facts to the functional cores. Isolate protocol transitions from I/O. |
| D-29 | Give each resource domain a single owner, epoch and destruction order. |
| D-30 | Keep application, extension and internal APIs distinct across Mix and Cargo. |
| D-31 | Require explicit transitions through validation, admission and dispatch. |
| D-32 | Bound execution and account separately for physical cessation. |
| [D-33](boundaries.md#callable-fingerprints) | Preserve one reviewed snapshot and version callable identities separately from build artifacts. |
| [D-34](native-rust.md#before-enabling-a-new-native-profile) | Establish memory, scheduler, allocator and unwind obligations per native profile. |
