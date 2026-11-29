# Architectural decisions

## Reading this record

These decisions specify the intended architecture. A code location establishes an inspection anchor, not a claim that the entire contract has executed. The revised skeletons are the starting point for implementation; [validation](validation.md) records actual checks. No legacy compatibility layer, additional release train or production-readiness criterion is imposed on the skeleton phase.

## D-01. Three execution ports, one neutral model

`Core.Executor` resolves portable targets and carries local execution options. `Core.Service` is the local invocation/resource interface of an endpoint, pool or alternate selector. `Core.Binding` performs transport-specific connection, dispatch and disconnect. Core declares behaviours and pure validation/reducers; it performs no resolution, I/O or process management. Requests carry bounded values, Operation, scope, trace, attempt and remaining-duration budget; host-local requirements are not serialized as credentials. `Target.node` describes placement of the Elixir authority, not the guest's host. The initial Executor accepts local placement only.

Direct workers need no scheduler; a pool has no physical admission authority. Alternative languages and bindings implement the same neutral contract while negotiating their actual guarantees. Do not build a universal language IR or speculative distributed runtime in Core.

**Anchors:** `snakepit/core/snakepit_core/lib/snakepit/core/{executor,service,binding,request,target,attempt,outcome,value}.ex`; `snakepit/guides/execution.md`.

## D-02. Ten source components, two flat products

Five existing Pit projects remain. Bridge has five: Runtime, Compiler, Env, Observer and composition. Env owns explicit Python environment resolution independently of all other product components. Observer owns acquisition and effectful build orchestration, depends on Env and Compiler only, and exposes `SnakeBridge.Build` under its original module name (no composition facade). Compiler remains dependency-free and does not load Runtime. Runtime uses neutral Core in source development and never depends on Python tooling or the effectful Pit components.

Neither a separate ABI Mix project nor a separate telemetry, authorization, scheduling or resource project is justified. The ABI and environment evidence cross dependency boundaries as data. Source independence is not a promise of separate installed dependency closures after flat publication. Two tooling roots and two Bridge integration fixtures bring the total to fourteen Mix files. The guest Python wheel/sdist is not an OTP app.

**Anchors:** [Source graph](diagrams/02_source_graph_and_weld.md); both roots' `mix.exs` and `build_support/weld.exs`; Bridge `tools/*/mix.exs`.

## D-03. Explicit configuration as a subtractive rule

No product-specific OS variable is necessary or consulted to select a topology, provider, remote endpoint, credentials, generation options, build dependency or fixture. Explicit function arguments and startup options are preferred. Use host `config/runtime.exs` and OTP application configuration only for actual host-global dependency policy (e.g. gRPC maximum message length). Do not replace OS globals with hidden Application environment reads in library components. Mix/Hex conventions remain their own tooling; `PATH`, `HOME`, `TMPDIR` are ordinary OS conventions. A resolved interpreter may be explicitly selected by executable name and resolved via PATH. It must never be silently discovered as a fallback.

`Env.Resolution` carries an executable, evidence and child-only environment overrides. Use absolute interpreter resolution and installed guest entry points rather than virtualenv activation. For uninstalled bundled assets the launcher supplies its own restricted child `PYTHONPATH`; do not merge arbitrary caller-provided Python paths. GPU/external library settings or a Systemd EnvironmentFile are explicit workload configuration, not Pit control configuration. Credential file paths are passed as options; secrets do not enter manifests or diagnostics. The test fixture Config file is trusted executable Elixir configuration, loaded in an isolated copy; it is not a new ambient runtime control plane.

**Anchors:** both `guides/configuration.md`; Bridge `tools/snakebridge_env/lib/snake_bridge/env.ex`, `apps/snakebridge/lib/snake_bridge/guest.ex`, `scripts/check_runtime.sh`.

## D-04. Fixed source graph; explicit publication adaptation

Pit owns neutral modules and canonical `snakepit_channel.proto`; Bridge owns semantic guest and Python channel bindings. No neutral module copies in Bridge. The `.proto` is not duplicated as an authored source. The normal Bridge Runtime Mix declaration always names the sibling `:snakepit_core` path. Publication substitutes it with ordinary `{:snakepit, "~> 1.0.0"}` in an isolated staged workspace. `scripts/prepare_publication.py` checks the exact authored declaration, constructs content-addressed source staging under `.publication/`, and validates staged authored files before reuse. Staged build caches/lock resolution are separate. `scripts/weld.sh` operates on the staged root with real Weld. This avoids dependency mode environment variables, unsupported manifest keys and mistaken app aliases. It is not a claim that Weld's actual projection has run. No source checkout mutation is needed.

The published products must contain their own internal closure only, with public app identities and correctly mapped private assets. Both projection guardrails reject leaked private component apps. The source graph can require explicit Pit composition in a host that chooses the standard Pit Executor. At publication Bridge depends on the complete Pit package. Independently deployed guests use a staged Python distribution built from canonical guest/channel trees and schema identity; they need neither the BEAM checkout nor Observer. Source asset lookup uses actual owning module/application and becomes the flat app's `priv` lookup after projection. See [02](diagrams/02_source_graph_and_weld.md) and [06](diagrams/06_configuration_environment_and_generation.md).

**Anchors:** Bridge `scripts/prepare_publication.py`, `scripts/weld.sh`, `build_support/weld.exs`, `python/assemble.py`; both `scripts/check_projection.exs`.

## D-05. Runtime identity and supervision follow authority

Host explicitly supervises `Snakepit.Runtime`. Defaults are convenience names only. An isolated runtime supplies `name:`, `registry:` and `authority_id:`; `%Snakepit.Runtime.Ref{authority_id, registry}` contains no stale supervisor PID. Registry starts before Runtime.Children under `rest_for_one`; Children uses `{:via, Registry, {registry, :runtime_children}}`. Endpoint/owned pairs and pools are sibling children under `one_for_one`; an owned endpoint and custodian have a `one_for_all` supervision relationship. Each effect-local task supervisor follows its owning coordinator. A pool restart cannot invalidate a healthy worker's resource identity by itself. There is no process per scope, reference, generated binding or observation.

`SnakeBridge.Context.executor_options` carries local resolver options, forwarded to the Executor on invocation and resource paths. The standard resolver uses `runtime:` to resolve the current named Registry. Pool forwards through its own configured resolver and original caller identity. The default runtime name is not a global authority discovery mechanism; portable IDs are not converted into dynamic atoms. Multiple local authorities require explicit routing, not implicit distributed placement.

**Anchors:** Pit `core/snakepit/lib/snakepit/{runtime,executor}.ex`, `core/snakepit/lib/snakepit.ex`; Bridge `core/snakebridge_runtime/lib/snake_bridge/{context,runtime}.ex`.

## D-06. Eligibility is derived; Endpoint remains final admission authority

`Core.Eligibility` separates lifecycle phase, transport state, readiness, admission, worker/authority/incarnation/session identity, sequence, capability facts, labels, profile, resource facts, environment claims and unresolved cleanup diagnostics. A point-in-time `describe` may show `:busy`; structural notifications deliberately omit per-request busy transitions. A snapshot is not a reservation. Core `Requirements` validates bounded, neutral conjunctions of exact/nested facts, optional profile and approved fences. It does not implement Python package semantics. An empty approved-fence set matches nothing; nil is absence of that requirement.

`Service.describe/1`, `subscribe/2`, `unsubscribe/2` and corresponding Executor `/2`, `/3`, `/3` operations are optional extensions, not new obligations of every direct Service. Subscribe returns token, source PID and initial descriptor. The Endpoint monitors subscribers; Pool tracks source monitor and token, invalidates on source death, and schedules bounded resubscription while members are absent. In source, `:snakepit_eligibility` includes token and descriptor; token/source identity fences replacement, sequence orders observations within an epoch. An epoch is opaque, not a sortable time. Structural transition rate avoids a per-call acknowledgement protocol. No reservation-offer RPC and no credit/ack protocol.

Pool filters unscoped candidates by suitability and locally accounted reservations. Its pure `Policy.select/4` ranks the filtered list; Model checks the result against that list and affinity. It need not know the requirement format beyond filtering. If a custom executor lacks observation ports, the skeleton supports the legacy-neutral direct selection path for jobs without requirements; a requirement cannot be satisfied by missing facts. Endpoint checks current capabilities and requirements even after selection. Queue/active/deadline limits remain explicit. Default membership disjoint across pools within one configured topology; explicit `allow_shared_workers: true` opts in to contention. Scoped operations route to their original member and are not moved on selection failure.

Reselection: only a matching `:rejected` result proving non-dispatch, for an ordinary **unscoped invoke**, with reason in `busy`, `worker_busy`, `draining`, `quarantined`, `target_unavailable`, `session_lost`, and time/caller remaining. Exclude tried targets, retain original request and attempt correlation and budget, never retry completed or unknown outcomes. Scope-open reselection is not allowed by this contract (its public result shape cannot always prove creation did not occur). Additional retry/circuit policies must preserve this boundary.

**Anchors:** Pit Core `eligibility.ex`, `requirements.ex`, `service.ex`, `executor.ex`; `core/snakepit_pool/lib/snakepit/{pool.ex,pool/model.ex}`; `core/snakepit_worker/lib/snakepit/worker/endpoint.ex`.

## D-07. Session loss, settlement, cleanup and readiness are independent

gRPC already carries protocol and session identity on the wire. The local Binding hello exposes worker, incarnation, capabilities and, for session-bearing bindings, session ID, binding reference, event source and protocol version. Session notifies its connecting owner with `{:snakepit_binding_event, ref, {:session_lost, fence}}`; Endpoint validates current ref and worker/incarnation/session fields, and monitors the current event source. A valid peer session-loss rejection also marks the session lost. This does not require new protobuf fields. Ignore stale events. A healthy direct custom binding without a network session does not claim gRPC semantics.

Idle loss withdraws readiness and revokes local scope routes. Attached endpoints never claim remote cleanup or kill authority. Active loss marks transport unavailable and settles active work separately: a matching completed result remains completed, but a live handle may no longer be usable. A confirmed scope-open whose session is lost must not publish a usable scope. Unknown execution or post-dispatch cleanup failure quarantines the incarnation. Same-incarnation reconnect after uncertainty is prohibited; a fresh connection advances authority epoch. Owned retirement is allowed only under valid custody authority. Session loss is not evidence of guest cessation, lease cleanup, finalizer success or physical capacity reclamation.

Healthy pre-dispatch explicit close rejection retains the scope and owner; successful close removes it. Ownerless cleanup is a distinct obligation. Post-dispatch failure, unknown cleanup or failed finalizer keeps the whole-incarnation safety boundary. Use bounded `cleanup_status` and `unresolved_cleanup_count` diagnostics, not a per-resource mirror; a count is known obligations, not a census of guest objects. Guest remains sole object authority. Resource release and close ignore ordinary deployment suitability requirements; they still obey admission, scope and security fences.

Capability schema `snakepit.capabilities/1` uses a bounded map: `operations` keyed by exact namespace, `guarantees`, namespaced `extensions`, `trust_profile`, `claims` and any limits. Pit does not interpret Python awaitable or cursor semantics. The initial guest advertises `snakebridge.python/1`, not an unversioned namespace, and `snakepit.resource` only when authorized. Versioned operation availability is enforced by Endpoint before dispatch. Existing unversioned custom binding facts remain an explicitly limited source seam; do not infer unsupported capabilities. Protocol version, operation namespace version, and generated ABI are distinct.

Warmup is an optional configured ordinary Operation with a finite budget, admitted through Endpoint's existing attempt machinery in an administrative phase. Configured warmup is required for workload readiness in the current skeleton. It may establish guest-incarnation-owned state; no invented caller scope or handle export. Failure keeps the endpoint unavailable; uncertainty follows quarantine rules. No second initialization scheduler.

**Anchors:** Pit `extensions/snakepit_grpc/lib/snakepit/grpc/{session,binding,codec}.ex`, Worker `endpoint.ex`; Bridge channel `lease.py`, `server.py`, guest `guest.py`.

## D-08. Drain and membership changes preserve resource routes

Endpoint owns drain transitions. `drain/2` accepts `scope_policy: :wait | :close_scopes | :invalidate` and finite `timeout_ms`; a successful call acknowledges initiation, not retirement. `:wait` permits existing scoped work and cleanup, but rejects new scope/unscoped work. `:close_scopes` completes admitted work, closes existing scopes and refuses new workload; `:invalidate` revokes local routes and records unresolved obligations. The deadline escalates toward invalidation without asserting cessation of active work. Pool's `exclude_member/2` removes a member from new unscoped/scope selection but keeps existing affinity routes; physical removal is a distinct subsequent operation once obligations are resolved. The skeleton does not claim fully dynamic topology or autoscaling.

**Anchors:** Worker `endpoint.ex` (`handle_call(:drain,...)`, `advance_drain/1`); Pool `pool.ex`, `pool/model.ex`; Pit `snakepit.ex` management facade.

## D-09. Owned custody requires positive containment and exclusive authority

The provider interface persists recoverable immutable intent before launch; inspect/reclaim refer to the original containment, not a recycled PID. `:absent`/`:gone` prove no owned physical capacity remains. A missing launch receipt is not absence. Reconcile declared lifecycle stores before new children, even if the desired worker list is empty. Store declarations persist until obligations are positively retired. Failed connection/start preserves the established custodian and durable obligations. `inventory/1` is optional, bounded and read-only. Ordinary shutdown makes bounded reclamation attempts only with valid custody authority.

Systemd system-manager (254+, unified cgroup v2, permissions and supported account) is the concrete owned provider. It verifies unit identity, controller jobs and cgroup population/absence under stated assumptions. Manager-domain unit identity hashes `{store_namespace, intent.id}`; namespace defaults to expanded recovery directory or explicit stable name. Config rejects duplicate declared store locations/namespaces in the local topology. Operators must ensure distinct stores across concurrent deployments do not address the same manager namespace. Use consistent canonical directory identity; a path string alone does not resolve symlink aliases or fence another operator.

Exclusive store authority is deployment-enforced throughout custody. An optional `authority_check` is a predicate, not native BEAM `flock`, a distributed lease, or atomic kernel fencing. An explicit `Lifecycle.authority_lost/1` withdraws admission/quarantines locally; the lifecycle shell/provider check before mutations, but a check cannot cancel an already accepted OS action. Do not reclaim unilaterally after losing authority. Recovery requires an authorized holder. A stronger lock/claim mechanism can implement the same provider contract; there is no compulsory Port-lock or NIF process.

Portable local development uses an externally managed attached guest. `Snakepit.Local.dev_store/1` constructs an explicitly selected supported Systemd profile or errors; prerequisite checks are not containment proof. User-manager support or another owned provider is allowed only with equivalent containment, recoverability and limits. A best-effort POSIX process group cannot implement the current positive-reclamation contract (escaped descendants and PID reuse). Temporary developer launchers may offer best-effort process cleanup outside owned custody.

**Anchors:** Worker `lifecycle.ex`, `owned.ex`, `systemd.ex`; Pit `runtime.ex`, `local.ex`; `guides/ownership.md`.

## D-10. Environment intent, evidence and approval are distinct

Env is independent of Runtime, Compiler and Pit. `Env.Spec` records explicit provider/interpreter intent and package/lock declarations. `Env.Resolution` contains local executable and child-only overrides plus `Env.Evidence`. Existing, uv and venv providers expose resolution and explicit preparation plans. Resolving an existing interpreter or computing a plan does not install packages. Preparation execution, lock resolution, diagnosis and hardware/wheel policy are implementation-phase capabilities. No silent fallback or package repair on compile/boot.

Recorded observation provenance describes what was observed. A portable evidence record can include operator attestation, but does not itself prove deployment compatibility. Host policy calls `Env.Compatibility.approve/4` for a generation and current worker fence, using evidence supplied by the host. `approvals/1` groups accepted fence records; `Context.generation_approvals` is an optional explicit enforcement policy. The Runtime matches generation ID and intersects approvals with any Context approved fences using `Core.Requirements`. Unknown generation or changed fence fails admission when this policy is selected. Omitted approvals select structural-only execution, not an environment certification. Host must refresh approvals on evidence/policy changes. Do not bake observed platform, Python patch version, GPU or mutable deployment labels into generated call sites.

Generated descriptors carry explicit ABI and semantic lowering identity; Runtime lowers the exact versioned operation and Endpoint checks its support. Neutral host constraints remain local; direct remote clients still encounter guest authorization. No Python package-version evaluation inside Core, no provider struct in generated descriptors, and no Runtime dependency on Env. Compiler validates recorded observation data without importing effectful providers.

**Anchors:** Bridge `tools/snakebridge_env/lib/snake_bridge/env.ex`, `env/providers.ex`; Runtime `context.ex`, `runtime.ex`, `python.ex`; Compiler `compiler/environment.ex`.

## D-11. Guest trust and extension seam, not a second execution authority

Channel owns authentication, bounded framing and leased session admission; `Guest.execute` owns serial semantic preflight, resource authority, outcome construction and handle publication. `GuestRouter` authorizes exact versioned namespaces before reflective lookup/import. `GuestAdapter` in `router.py` exposes `namespaces`, `prepare(name, payload)`, and `invoke(prepared)`; application routes are explicit `app.*` versioned namespaces and duplicates are rejected. Adapter code is trusted deployment code, not an adversarial sandbox. The minimal seam has no independent session/handle table, attempt settlement, or guest-wide cleanup. Adapter initialization/lifecycle can be extended inside this boundary.

`trusted_ffi` enables reflective `snakebridge.python/1`, scoped `snakepit.resource` controls and explicit named adapters; it is for trusted callers. `constrained_service` disables reflective and generic resource operations by default, exposes only declared named operations and strict copied results; it does not provide arbitrary handles. Generic allowlists cannot sandbox Python reflection. Any future constrained handle support needs explicit per-handle operation and lifetime authorization. Resource control requests validate request/payload scope consistency (creation proposes a new scope, not an already bound scope). A BEAM PID is never a remote credential.

**Anchors:** Bridge Runtime `priv/python/snakebridge_guest/{guest,router}.py`; channel `server.py`, `__main__.py`; Pit `grpc_protocol.md`.

## D-12. Python results, activities and cursor publication

The neutral tagged-value system remains bounded and distinguishes text/bytes/maps/extensions/handles. Context controls result policy without stealing keys from Python kwargs. `:copy` recursively copies known values and exports opaque leaves only in an authorized scope. `:strict_copy` refuses opaque leaves, no handle export. `:ref` exports root value as a scoped reference. Explicit materialization requests a copied snapshot of a handle, does not release it, and preserves normal bounds. Python omission is absent input, not `None`. Cursor control envelopes remain control data, not opaque root references.

Initial awaitable policy is `refuse`. Detect awaitables produced by calls (including sync callables returning them); close newly returned coroutine objects when safe and report `unsupported_awaitable` as a completed semantic failure. Do not automatically cancel an externally owned task or promise undone effects. Ordinary awaitables are not exposed as raw successful handles. Async event-loop ownership and concurrent physical admission are separate future contracts.

Cursor advancement is irreversible. Guest records an advanced cursor in its current transaction; a failure in semantic encoding, bounded Value validation or final whole-frame encoding invalidates that cursor and discards staged result handles. Return `cursor_item_encoding_failed` with `advanced`, `cursor_invalidated` and cleanup status when the terminal error can be encoded; guest retains failed cleanup truth. Exhaustion is distinct from iterator exceptions and post-advance encoding failure. Actual response delivery after commit is outside the transaction: loss of a terminal reply remains unknown, never replay `next`. A failed/hung cleanup follows incarnation-level uncertainty/quarantine. No automatic push-stream or callback machinery.

**Anchors:** Runtime `context.ex`, `runtime.ex`, `python.ex`, guest `guest.py`, `values.py`; channel `server.py`.

## D-13. Pure compilation, explicit acquisition and non-circular identity

Observer runs bounded subprocess acquisition; `SnakeBridge.Build` performs filesystem orchestration in Observer, not composition. Compiler consumes recorded normalized observations, never imports Python, reads files or discovers host modules. Preserve descriptor kind (including native method descriptors), signature alternatives, provenance, activity/effects/resources, omissions/defaults and unavailable symbols. Observation schemas `/1` and `/2` are supported by normalization; failed observations become facts with missing/import/inspection availability and unknown shape. Signature evidence and runtime availability are not interchangeable. Default strict required selection; optional missing symbols can be omitted explicitly, stub-only symbols require explicit `:allow_unverified`. The skeleton supports `:strict | :omit` missing policies, not diagnostic stub emission. Rich stub/documentation acquisition and convenience generation remain within this design but are implementation work.

`Compiler.plan/3` (default options make `/2` callable) owns selected bindings, names, arities, paths and exports. Options specify generated namespace, supplied reserved modules, missing/stub policy, input identity. Reject framework prefixes, supplied host module names, reserved metadata names and duplicates/path collisions. Host inventories are supplied explicitly, not discovered by pure Compiler. ABI 1 uses context, positionals, kwargs and optional receiver (`/3` or `/4`). Dynamic calls pass explicit ABI too. Runtime rejects unsupported ABI before dispatch. Required semantic operation facts flow through lowering and Endpoint; immutable generated IDs do not freeze deployment policy.

Generation identity uses explicit `snakebridge.compiler/2`, `snakebridge.abi/1`, canonical sorted Plan/input identity and plan digest, not an owning app's name/version or emitted source bytes containing their own ID. Emitter embeds ID; `SnakeBridge.Build` writes new output files and commits `snakebridge.generation/2` manifest last. Manifest records compiler/ABI, generation/plan/options/input digests, namespace, observation environment and file/module/export hashes/inventory. Availability policy participates in options/plan digest. `verify` checks manifest and file set/hashes; `verify_reproducibility/4` re-plans and compares identity/output offline. Separate native export comparison validates compiled outputs when executed. No mutable current pointer, writer-lock recovery, implicit install, compile-time generation or hidden module scanning.

**Anchors:** Compiler `compiler.ex`, `compiler/observation.ex`, `compiler/environment.ex`; Observer `build.ex`, `observer.ex`, `priv/python/snakebridge_observe`; Runtime `runtime.ex`.

## D-14. Standard observability, no additional scheduling process

Leaf Pit projects retain zero external dependencies. Inject optional `telemetry_sink` (event, measurements, metadata) into Worker/Lifecycle and Pool; default composition uses ordinary synchronous `:telemetry.execute/3` and declares dependency directly. Failure isolation guards arbitrary callback exceptions/throws/exits; a handler must be fast and nonblocking and must not grant admission or own correctness. A handler that blocks or kills the process remains a host integration risk; callbacks are not a sandbox. Preserve causal context and paired span semantics when implementing instrumentation; do not add a lossy default reporter GenServer or assume existing events constitute full span coverage. Exporters and dashboards remain ordinary integrations.

**Anchors:** Pit `core/snakepit_worker/lib/snakepit/worker/observation.ex`, `core/snakepit_pool/lib/snakepit/pool/observation.ex`, composition `runtime.ex`, `mix.exs`.

## D-15. Honest initial profile and future placement

One BEAM node initially resolves authority. Networked guests are first-class; distributed BEAM ownership is not implemented by the optional node field. Duration budgets cross hosts, not absolute monotonic timestamps. Trace/request/attempt/session/authority epoch/incarnation/scope identities serve separate purposes. Traces do not authenticate, deduplicate or authorize retries. Future placement-aware executors must establish owner sessions, fencing, routing and failure semantics without weakening these guarantees. Transport and Python semantic extensions need their own negotiated profile. Durable acceptance, callback reentrancy, push streams, shared-memory/GPU exporter lifetimes, concurrent or embedded execution are conditional extension seams, not initial features.

## Decision evolution and reconciliation

The original architecture was organized around eight component projects and explicit single-BEAM execution. Comparison against the November 27/28 design corpora and both legacy implementations recovered environment and observation/build boundaries plus omitted mechanisms, resulting in ten components. The first review's release qualification framing was removed: missing implementation is not a missing architectural provision. The independent review (AD-01–AD-12 and D01–D05) selected mechanisms; full-source adjudication and the follow-up six critiques refined them. The owner subsequently imposed the zero-required-project-env-variable rule. The resulting architecture is expressed above, without carrying forward rejected alternatives as requirements.

| Review subject | Locked resolution |
| --- | --- |
| AD-01 / D03 | Two new Bridge tooling components; no ABI app; Build moves directly; both projection guards updated. |
| AD-02 | Structural eligibility subscription, no per-RPC busy broadcasts/ack protocol, bounded safe unscoped reselection. |
| AD-03 / D02 | Fenced loss events, independent settlement and cleanup; use existing wire identity. |
| AD-04 | Neutral capability matching, workload-ready transition and admitted warmup. |
| AD-05 | Systemd verified owned provider; no ProcessGroup owned fallback; explicit portable attachment. |
| AD-06 / D01 | Symbolic runtime references, disjoint default pool membership and cleanup-preserving drain. |
| AD-07 / D04 | Injected synchronous observation sinks, explicit Telemetry dependency in composition, no reporter process. |
| AD-08 | Named adapters in one Guest authority; exact versioned namespace and resource authorization. |
| AD-09 | Awaitable refusal; cursor invalidation through complete-frame encoding. |
| AD-10 | Context result policy and materialization; preserve literal kwargs and wrapper arity. |
| AD-11 | Existing/uv/venv resolution and explicit plans; independent Python distribution; portable host approval. |
| AD-12 | Extend existing IR, explicit ABI, canonical generation identity and namespace ownership. |
| D05 | Correct protocol comment; no wire change. |
| M01, M05 | Structural generated requirements separated from host compatibility policy; enforcement local vs guest explicit. |
| M02, M04 | Pre-dispatch close preserves scope; incarnation cleanup accounting; resource operations authorized. |
| M03 | Lifetime store exclusivity and namespaced containment; claim loss never authorizes reclaim. |
| M06, M07 | Independent asset ownership and explicit compiler identity unaffected by flat projection. |
| Executive override | No custom configuration environment variables; isolated publication staging and explicit integration profiles. |

Historical materials establish motivations and failure criteria, not alternative active specifications. The implementation-phase plan remains separate.
