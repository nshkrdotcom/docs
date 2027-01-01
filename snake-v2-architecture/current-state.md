# Current source baseline and design status

**1 January 2027.** These commits are synchronized on x86-64 Linux under WSL and native Windows. The [qualification record](qualification.md) records which checks ran at each revision.

| Repository | Consumer revision | Role |
| --- | --- | --- |
| SnakeBridge | `19b3e4f4ed13a889a9c21f8d296b7d6c4444b283` | Binding compiler (`DiscoveryIR`/`SemanticIR`/`LoweringPlan`, `RustType`), schema 3 sealing with guest message 4 and value encoding `pg3/1`, language semantics, launch preparation and generated client runtime |
| Snakepit | `8e853b83c23f45273941a629de7c287673c90afc` | Neutral execution contracts, serial Guest with PG3 (`PG3\0`, `protocol=4`) compact binary framing, `Carrier` abstraction, optional scheduling and composition |
| Sub | `0a793663ee7ed53a16c75d44b6fa3ecf58cc2601` | Native process custody and bounded transport, selected by an adapter |

Use sibling checkouts. A remote controller can omit local Sub binaries with `config :sub, native: :none`. No checkout of a second Sub tree is needed.

## Status vocabulary

- **Current source:** concrete code and callable composition at the inspected commits. A test or scenario in source is evidence of intended checks, not evidence of a fresh passing run.
- **Reported development evidence:** source guides or returned host records identify an exercised configuration. Support is bounded to the stated artifacts, platforms and checks. Where guides differ, use the more conservative qualification boundary.
- **Partial / separate qualification:** implementation or contract exists, but the complete consumer or failure matrix has not been established here.
- **Design / future:** retain the intended capabilities, protocol requirements and alternatives; do not interpret them as a working feature, package name, switch or deployment guarantee.

## Active development scope

Each repository's root `mix.exs` is authoritative: `blitz_workspace[:projects]` selects ordinary Mix QC, and its adjacent comments identify active qualification-only projects. `AGENTS.md` directs contributors to this boundary. Do not derive the active scope from directory discovery or the mere existence of tests. The root workspaces use Blitz 0.5.0, not a runtime dependency. The following is the selection at the inspected pins.

| Repository | Routine Mix project roots | Active qualification-only roots / fixtures | Future Mix projects |
| --- | --- | --- | --- |
| Snakepit | `core/snakepit_core`, `core/snakepit`, `core/snakepit_pool`, `core/snakepit_runtime`, `extensions/snakepit_sub`, `extensions/snakepit_sub_ind`, `integration/contracts` | Native, Python and codec qualification via their owning tools; no additional active child Mix projects | `extensions/snakepit_grpc`, `extensions/snakepit_jobs` |
| SnakeBridge | `apps/snakebridge`, `core/snakebridge_runtime`, `core/snakebridge_compiler`, `tools/snakebridge_env`, `tools/snakebridge_observer`, `integration/consumer`, `integration/runtime` | `integration/contracts`, `examples` | None |
| Sub (external dependency) | `core/sub_core`, `core/sub_host`, `core/sub_agent`, `core/sub_ind_core`, `apps/sub`, `integration/combined` | `integration/local_consumer`, `integration/remote_only`, `apps/sub/test_fixtures/boundary` | None |

Future projects may retain and run their own standalone tests; active dependencies, shared tests, CI, formatting and analysis must not select them. Neutral Endpoint and session contracts stay active without gRPC. No active Python SDK gRPC extra or Protobuf fixture operation remains. Promotion requires review of an implemented integration, not simply a successful isolated suite. See [working method](working-method.md) and [qualification](qualification.md).

## Current execution profiles

| Profile | Status and actual composition |
| --- | --- |
| Borrowed executor | Core contract; `snakebridge_runtime` can use an explicitly injected `Core.Executor.invoke/3` without a worker or native custody. The selected backend must provide its own guarantees. |
| Linked serial stdio | Main source path. `SnakeBridge.Direct` resolves a pinned deployment; `Snakepit.Direct.start_link/2` calls `Snakepit.Sub.Binding.launch/2`; `Worker.Guest` owns one serial gate and an asynchronous Sub session. Null guest TTL, no lease renewal. Source consumer asserts two additional BEAM processes and one Port per client, above the started-app baseline. Native guardian and guest are additional OS processes. No Pit Runtime Registry or Pool is required. |
| Local IPC | Local Direct and Independent can select `channel: :local` on supported x86-64 and AArch64 Linux. A BEAM owner uses an abstract Unix socket and checks peer PID and effective UID. Explicit `{:local, helper_path}` uses the Rust relay on Linux or Windows named pipes. Both use mutual proofs, managed bootstrap and the same serial PG3 messages. Failure terminates the session without fallback. |
| Local Independent | `snakepit_sub_ind` (`sub_ind_core`) with `SubInd.Local.client()` from consolidated `apps/sub` (`:sub`, `priv/installed-subd_ind.json`) plus a private intent record and renewable custody. Same `Worker.Guest` and generated API. Reported development evidence includes controller loss/reclaim. Reclaim is management cleanup, not resumption, old-handle revival or automatic call replay. |
| Remote Independent | Authenticated native agent, approved target profile, same serial PG3 guest protocol. `SubIndRemote` from consolidated `apps/sub` (`config :sub, native: :none` for zero-Rust controllers) and `sub_ind_core` handle the network custody route; no BEAM or Pit execution authority on the target is required. See [qualification](qualification.md) for the separate cross-host gate. |
| Full facade, `pool: false` | `SnakeBridge.start_link/1` explicitly delegates to Direct; it adds no scheduler or runtime registry. The API rejects `pool: true` and does not implicitly select `pool: false`. |
| Fixed-member pool | Current explicit composition: start ready endpoints independently, obtain `member/1` descriptors, start `Snakepit.Pool` with `members:`, use its context with Bridge. `integration/contracts/full.exs` covers two members, calls, scoped resources, and pinned reuse after stopping the pool. One coordinator, the same endpoint gate, caller executes selected route. No automatic provisioning; wider scheduling/managed pool qualification remains open. |
| Named Runtime / attached Endpoint | Active `snakepit_runtime` composition and `Worker.Endpoint` contracts and owning tests. Registry, service resolution, and lifecycle-provider seams are present. They are not the generated Direct Guest tree. End-to-end attached gRPC is future work, not an active transport. Owned generic Runtime providers and full attached qualification are distinct from Direct. |
| Attached gRPC (future) | `extensions/snakepit_grpc` is a separate client Mix project with standalone tests and Protobuf projections; it is not selected by Blitz, used by active cross-project tests, or shipped with a compatible Python/Rust server. |
| Durable jobs (future) | `extensions/snakepit_jobs` has a private SQLite copied-value implementation (`jobs_v2`) and standalone tests; it is excluded from active QC and dependencies. Principal-bound `DurableIntent` submission explicitly defers. Schema-5 job design, runner and network authority guarantees are not an active product profile. |
| Remote BEAM authority, concurrent/streaming/embedded profiles | Contract seams and design work, not the exercised generated baseline. No distributed scheduler, live-handle migration, transparent recovery or generic exactly-once execution. |

## Ownership at failure

Sub keeps custody and stop traffic separate from managed I/O. Direct and Independent listeners share the session and data implementation. The native owner retains the original child through bootstrap failure. A final result and proof of cleanup are distinct.

Pit admits the conversation. The stable host prepares an attached guest and retains its admission through endpoint replacement. Creating a fresh owner cannot clear earlier debt. The caller confirms publication independently of the read acknowledgement. Bridge stages conversion and handle publication under one cumulative operand budget. A lost reply after dispatch cannot authorize replay.

## Actual authority and source landmarks

Paths below are relative to the named repository. These are source references, not new dependencies or executable instructions.

| Boundary | Source |
| --- | --- |
| Public pinned API / deployment verification | Bridge `apps/snakebridge/lib/snake_bridge.ex`, `snake_bridge/direct.ex`, `snake_bridge/launch.ex` |
| Caller semantics | Bridge `core/snakebridge_runtime/lib/snake_bridge/{context,runtime,authority,python,rust,result}.ex`; `Context` defaults to `Request.default_budget_ms()` (5,000 ms, max 24 h). Generated named-argument wrappers project `{:ok, value}` / typed errors; `_outcome` exposes the receipt. |
| Immutable binding build | Bridge `core/snakebridge_compiler/lib/snake_bridge/compiler/`; `tools/snakebridge_observer/lib/snake_bridge/{observer,build,cargo}.ex`; `tools/snakebridge_observer/lib/linked.ex`; `integration/contracts/{generate,prepare}.exs` |
| Neutral data and decisions | Pit `core/snakepit_core/lib/snakepit/core/`; `snakepit/inbox.ex` is explicitly effectful bounded ETS/alias infrastructure in the same package, not a pure reducer. |
| Actual serial execution | Pit `core/snakepit/lib/snakepit_direct.ex`, `snakepit/worker/guest.ex`, `snakepit/worker/guest/state.ex`, `snakepit/worker/publication.ex`, `snakepit/custody.ex`. Guest is the effectful Executor; State is the deterministic reducer. `Worker.Endpoint` is a separate attached/generic path. |
| Current guest wire | Pit `core/snakepit/lib/snakepit/core/{frame,framing,guest_message}.ex`, `contracts/{pit-core.schema.json,pit-guest.schema.json,frame-vectors.json}`, Python and native SDKs. `Frame` lives in Worker package, not neutral Core. |
| Custody adapters | Pit `extensions/snakepit_sub/lib/snakepit/sub/binding.ex` and `extensions/snakepit_sub_ind/lib/snakepit/{sub/independent,intent}.ex`; `guides/custody_port.md`. `Snakepit.Managed.Intent` is a module in the Independent adapter, not a separate Mix package. |
| Optional active composition | Pit `core/snakepit_pool/lib/snakepit/pool.ex`, `pool/model.ex`; `core/snakepit_runtime/lib/snakepit/{runtime,executor}.ex`. |
| Future extensions | Pit `extensions/snakepit_grpc/priv/proto/` and `extensions/snakepit_jobs/lib/snakepit/jobs.ex`; independent development projects, not live-stack dependencies. |
| Native custody | Sub `apps/sub` (single consolidated app with `config :sub, native: :none` opt-out and per-binary `installed-subd.json` / `installed-subd_ind.json`), `core/{sub_core,sub_host,sub_agent,sub_ind_core}`, `native/direct`, `native/independent`, `README.md` and `docs/maintenance.md`. Direct follows the original VM; Independent uses private namespace, original identity, and renewable custody. Linux root-only is Sub's generic default, but the Snakepit linked adapter requires supported process-group containment on Linux, Windows Job on Windows. Escaped descendants are outside the group guarantee. |
| Consumer evidence | Bridge `examples/README.md`, `guides/direct.md`, `guides/contract_development.md`, `integration/contracts/{live,full,measure,independent,denials}.exs`; Pit `integration/contracts`, `guides/{architecture,direct,composition_and_packaging,custody_port}.md`. |

### Binding and channel review

Python discovery accepts explicitly selected public names outside `__all__`. Variadics are refused by default. A reviewed `ignore_variadic` selection restricts the binding to fixed arguments. At overlapping arities a dynamic or JSON positional map or list remains data. Use `{:options, opts}` to choose options there. Keyword descriptors are checked during planning. Rust method overrides list only non-receiver arguments. Recursive decoders can borrow optional text and bytes. These changes leave the general unseen-library gate open.

## Qualified development evidence

Both hosts ran generated Rust and Python calls across twelve custody and interaction configurations. A new controller recovered each original guest after a hard halt. A separate check kept the old application socket open through controller death and verified stale handle rejection. See [qualification](qualification.md) for the routes and evidence.

Launched and attached guests share the protocol 4 trace check. Trace IDs use 32 lowercase hexadecimal characters. Span IDs and optional parent span IDs use 16. All must be nonzero. An invalid guest trace is rejected before dispatch, leaving the session available for the next call.

### Historical results before protocol 4

These rows record evidence for the revisions that produced them. Repeat each affected scenario on the current stack.

| Return | Observed scope and disposition |
| --- | --- |
| 004a–006 | Strict Credo, whole-stack Dialyzer, local/native tests, integrations, documentation and external custody qualification passed after correcting validation and ledger persistence in the custody dependency. Round 006 reconciled 72/72 selected local gates per host, including carried-forward applicable evidence. |
| 007–007a | Explicit Snakepit and SnakeBridge workspace checks passed on both hosts. |
| 008–009 | All five detached consumer modes executed on Windows and WSL; the external custody release boundary was corrected to avoid an unselected-provider dependency. Original namespace retirement was verified, and 12 Windows / 10 WSL closeout gates passed. |
| 010 | 19 selected gates passed on each host: active workspace CI, dependency checks, strict scoped Credo, production Dialyzer, owning docs, affected generation tests, offline Python synchronization and sealed-profile verification. The final publication receipts match all six checkouts to their live `origin/main` branches at the time of the run. Unaffected native and live checks retain their earlier input-specific evidence. |

Detached local source/release consumers (runtime-only, Direct, Independent, both providers and pooled Independent) are development-qualified on both hosts. A private signed Hex registry supplied detached client and host installs on both systems. Public publication and the separate Sub package installation matrix remain unqualified. Windows native development signing remains required. No future gRPC/Protobuf or Jobs gate belongs to ordinary QC. Prior authenticated route evidence, the pending current-pin rerun and the historical unresolved original custody intent remain separate obligations. Do not infer current hosted CI completion from the local publication receipts.

## Compiler IR, structural FFI, and closed wire type system

The compiler follows a three-stage IR (`DiscoveryIR` -> `SemanticIR` -> `LoweringPlan`).

- **Rust discovery and lowering.** The observer supplies structured argument, result and owner evidence from `rustdoc`. `RustType` matches public paths and observed canonical paths with structural generic arguments. An intervening module alone cannot establish a re-export. This evidence does not resolve arbitrary Cargo package aliases. Recursive codecs support selected list, map, tuple and option combinations. Nested options and lifetime-dependent return borrows are refused. Resource slots retain transactional borrow and consume checks.
- **Python static analysis & dynamic-by-default fallback (`static_analysis.py` + `LinkedFrontend` + `snakebridge_guest.linked`)**: Uses `griffe`, `mypy` oracle, and `stubtest` alongside live inspection to tighten closed wire types (including constructors via `__init__` and properties/attributes) while falling back cleanly to the bounded `"dynamic"` wire primitive (copyable scalars, lists, tuples/namedtuples, string-keyed maps, and nested `bytes` under `MAX_NODES=10_000`, `MAX_BYTES=1_048_576`, `depth<=32`) for untyped/`Any`/broad copyable unions. Hard fences remain enforced: `Callable`, `Coroutine`/`Awaitable`/`AsyncIterator`/`Generator`, `stub_runtime_drift`, `ambiguous_stub_overload`, `catchall_overload_fallback`, and `conflicting_type_policy`. In `examples/libraries.json`, manual Python `"types"` declarations dropped from 23 to 2 (only the polymorphic `PIL.Image.open` / `save` handle-overload selections).
- **Lifted Pit `Slots` & quarantine (`Snakepit 039ff56`)**: `Operation.Slots` carries bounded handles, extensions, `u64`, and exclusive handle consumes with pre-consumption validation, unresolved-cleanup quarantine, kernel peer-PID mismatch verification, and preserved native stream truncation.

## Identity and preparation

Linked preparation publishes `manifest.json`, `wrapper.ex` and `exports.json`. The host can supply an independently approved manifest digest to `Launch.profile/4`. The path binding identifies the launcher and, for Python, its virtual environment configuration. Before local acquisition the host rechecks the executable and the complete selected private site inventory, including transitive Python packages, extensions and bytecode. The isolated guest skips site initialization and loads the reviewed site explicitly. Keep the interpreter, system libraries, bindings and installed files protected throughout execution. The controller cannot inspect remote files through this mechanism. Obtain the new exact argv from target resolution before authorizing an agent profile.

Operation and interface identities are independent of the public wrapper name, generation, executable bytes and deployment. A generated request carries a semantic pair; the selected authority resolves its installed catalog, lowers and checks the result. The dedicated Linked path uses local installed approval; shared/attached/delegated dynamic policy retains its own exact-grant contract. Requirements beyond the implemented Guest subset must be refused, not silently satisfied by advertised capability facts.

## Current validation and lease details

`Core.Value.decode/2` returns the value from its bounded wire traversal; it no longer walks successfully decoded data a second time. Independent outgoing and semantic validation remain at their own trust boundaries. Current PG3 (`pit-guest.schema.json`), Core (`pit-core.schema.json`, including lifted `Slots` handles/extensions/`u64`/consumes), and the 72-vector `frame-vectors.json` corpus match Snakepit `5f12bd2` byte-for-byte in this docset.

Independent serial admission requires the remaining budget plus a positive reserve to fit strictly within one conservative joint native/guest grant. Lease defaults to 30,000 ms (3,000–300,000); reserve defaults to 500 ms and must be smaller than the TTL. Refresh can occupy the same lane and must recheck suitability against the original hard lifetime. A due timer is not processed expiry, and a guest's pre-commit lease check does not guarantee atomic completion by the deadline or roll back foreign effects. Native termination, settlement and cleanup remain independent evidence.

## Boundary rules for reading the older design

The current source graph is [02](diagrams/02_source_graph.md); Direct and Full are API/composition choices, not the former separate Direct/Worker/Managed Mix projects. Systemd-specific owned-provider material is retained as an alternative provider design (not the current Sub provider). The future standalone protobuf attached channel is excluded from active QC and distinct from PG3 serial stdio/IPC and from proposed PA1 inter-BEAM authority exchange. The design-only authority/jobs schemas remain separate from current serial contract copies. Broad language coverage, stream/callback/bulk transfer, concurrent sessions, stateless continuity, durable semantic jobs, compatible rolling upgrade and distributed authority are future or separately gated capabilities. See [qualification](qualification.md), not a design diagram, for what must be demonstrated.
