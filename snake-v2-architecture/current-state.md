# Current source baseline and design status

**Source reconciliation · 24 December 2026 snapshots (20:14:41).** This page and the **Current source** panels in the [diagram atlas](diagrams/README.md) identify the actual source composition. The remaining specifications are normative design contracts, not a claim that all profiles are implemented or qualified. Where a broader or older profile is described, its scope is identified. Do not use a proposed diagram as a deployment recipe.

| Repository | Inspected snapshot HEAD | Role |
| --- | --- | --- |
| SnakeBridge | `6b53293aaa59b170ee3caa489c2b6c3806b2842a` | Binding compiler, language semantics, launch preparation and generated client runtime |
| Snakepit | `8648afab89d8b7b0f5902a9729e415ed5c0b79b5` | Neutral execution contracts, serial Guest, optional scheduling and composition |
| Sub | `bf528b6542dffd8ebbc16895c424196842d9e193` | Native process custody and bounded transport, selected by an adapter |

The ZIP snapshots are the evidence base, including their working-tree source. HEAD identifies the archived checkout, not proof of a clean Git working tree. This reconciliation is static source inspection; it does not rerun the suites or certify a release. Source READMEs record development results, not a new measurement by this document.

## Status vocabulary

- **Current source:** concrete code and callable composition in the inspected snapshots. A test or scenario in source is evidence of intended checks, not evidence of a fresh passing run.
- **Reported development evidence:** source guides report an exercised configuration. Support is bounded to the stated artifacts, platforms and checks. Where guides differ, use the more conservative qualification boundary.
- **Partial / separate qualification:** implementation or contract exists, but the complete consumer or failure matrix has not been established here.
- **Design / future:** retain the intended capabilities, protocol requirements and alternatives; do not interpret them as a working feature, package name, switch or deployment guarantee.

## Current execution profiles

| Profile | Status and actual composition |
| --- | --- |
| Borrowed executor | Core contract; `snakebridge_runtime` can use an explicitly injected `Core.Executor.invoke/3` without a worker or native custody. The selected backend must provide its own guarantees. |
| Linked serial stdio | Main source path. `SnakeBridge.Direct` resolves a pinned deployment; `Snakepit.Direct.start_link/2` calls `Snakepit.Sub.Binding.launch/2`; `Worker.Guest` owns one serial gate and an asynchronous Sub session. Null guest TTL, no lease renewal. Source consumer asserts two additional BEAM processes and one Port per client, above the started-app baseline. Native guardian and guest are additional OS processes. No Pit Runtime Registry or Pool is required. |
| Local IPC | Explicit `channel: {:local, helper_path}` for local guests. `snakepit-local` binds a kernel-verified peer over Linux abstract sockets or Windows named pipes. It adds a helper process and Port, not a different executor. Stdio handles bootstrap; the ordinary guest frames cross IPC. Separate live/fault gate; no automatic replay or reconnect. Not a remote-agent carrier. |
| Local Independent | `snakepit_sub_ind` / `SubInd` plus a private intent record and renewable custody. Same `Worker.Guest` and generated API. Reported development evidence includes controller loss/reclaim. Reclaim is management cleanup, not resumption, old-handle revival or automatic call replay. |
| Remote Independent | Authenticated native agent, approved target profile, same serial PG2 guest protocol. SubInd handles the network custody route; no BEAM or Pit execution authority on the target is required. Forward-route and Windows-loopback evidence must not be promoted to reverse cross-host qualification; Bridge's current README retains that separate gate, despite broader wording in Pit's README. |
| Full facade, `pool: false` | `SnakeBridge.start_link/1` explicitly delegates to Direct; it adds no scheduler or runtime registry. The API rejects `pool: true` and does not implicitly select `pool: false`. |
| Fixed-member pool | Current explicit composition: start ready endpoints independently, obtain `member/1` descriptors, start `Snakepit.Pool` with `members:`, use its context with Bridge. `integration/contracts/full.exs` covers two members, calls, scoped resources, and pinned reuse after stopping the pool. One coordinator, the same endpoint gate, caller executes selected route. No automatic provisioning; wider scheduling/managed pool qualification remains open. |
| Named Runtime / attached Endpoint | Separate `snakepit_runtime` composition and `Worker.Endpoint` path. Registry, service resolution, and lifecycle-provider seams are present. Do not infer that the generated Direct Guest uses this tree. The optional gRPC client needs a compatible independently supplied service; no shipped Python gRPC server. Owned generic Runtime providers and complete end-to-end attached qualification are distinct from Direct. |
| Durable jobs | `snakepit_jobs` has a private SQLite copied-value implementation (`jobs_v2`); principal-bound `DurableIntent` submission explicitly defers. Schema-5 job design and end-to-end durable acceptance, runner and network authority guarantees are not the current product profile. |
| Remote BEAM authority, concurrent/streaming/embedded profiles | Contract seams and design work, not the exercised generated baseline. No distributed scheduler, live-handle migration, transparent recovery or generic exactly-once execution. |

## Actual authority and source landmarks

Paths below are relative to the named repository. These are source references, not new dependencies or executable instructions.

| Boundary | Source |
| --- | --- |
| Public pinned API / deployment verification | Bridge `apps/snakebridge/lib/snake_bridge.ex`, `snake_bridge/direct.ex`, `snake_bridge/launch.ex` |
| Caller semantics | Bridge `core/snakebridge_runtime/lib/snake_bridge/{context,runtime,authority,python,rust,result}.ex`; `Context` defaults to `Request.default_budget_ms()` (5,000 ms, max 24 h). Generated unary wrappers project `{:ok, value}` / typed errors; `_outcome` exposes the receipt. |
| Immutable binding build | Bridge `core/snakebridge_compiler/lib/snake_bridge/compiler/`; `tools/snakebridge_observer/lib/snake_bridge/{observer,build,cargo}.ex`; `tools/snakebridge_observer/lib/linked.ex`; `integration/contracts/{generate,prepare}.exs` |
| Neutral data and decisions | Pit `core/snakepit_core/lib/snakepit/core/`; `snakepit/inbox.ex` is explicitly effectful bounded ETS/alias infrastructure in the same package, not a pure reducer. |
| Actual serial execution | Pit `core/snakepit/lib/snakepit_direct.ex`, `snakepit/worker/guest.ex`, `snakepit/worker/guest/state.ex`, `snakepit/worker/publication.ex`, `snakepit/custody.ex`. Guest is the effectful Executor; State is the deterministic reducer. `Worker.Endpoint` is a separate attached/generic path. |
| Current guest wire | Pit `core/snakepit/lib/snakepit/core/{frame,framing,guest_message}.ex`, `contracts/{pit-core.schema.json,pit-guest.schema.json,frame-vectors.json}`, Python and native SDKs. `Frame` lives in Worker package, not neutral Core. |
| Custody adapters | Pit `extensions/snakepit_sub/lib/snakepit/sub/binding.ex` and `extensions/snakepit_sub_ind/lib/snakepit/{sub/independent,intent}.ex`; `guides/custody_port.md`. `Snakepit.Managed.Intent` is a module in the Independent adapter, not a separate Mix package. |
| Optional composition | Pit `core/snakepit_pool/lib/snakepit/pool.ex`, `pool/model.ex`; `core/snakepit_runtime/lib/snakepit/{runtime,executor}.ex`; `extensions/snakepit_grpc/priv/proto/`; `extensions/snakepit_jobs/lib/snakepit/jobs.ex`. |
| Native custody | Sub `apps/sub`, `apps/sub_ind`, `core/sub_core`, `native/direct`, `native/independent`, `README.md` and `docs/maintenance.md`. Direct follows the original VM; Independent uses private namespace, original identity, and renewable custody. Linux root-only is Sub's generic default, but the Snakepit linked adapter requires supported process-group containment on Linux, Windows Job on Windows. Escaped descendants are outside the group guarantee. |
| Consumer evidence | Bridge `examples/README.md`, `guides/direct.md`, `guides/contract_development.md`, `integration/contracts/{live,full,measure,independent,denials}.exs`; Pit `integration/contracts`, `guides/{architecture,direct,composition_and_packaging,custody_port,grpc_protocol}.md`. |

## Identity and preparation

The current linked preparation publishes an exact three-file release directory (`manifest.json`, `wrapper.ex`, `exports.json`). The release manifest uses integer schema 1 and binds the target, executable hash, environment/SDK inventory and file hashes. Its exact-byte SHA-256 is the deployment pin. The export-table SHA-256 is the release identity. A separate trusted installation binding carries local launcher/environment paths; those paths do not determine the portable deployment pin. Generic compiler `generation/2` manifests are a different build artifact. Neither is proof of publisher trust. The host must approve the selected artifacts and target.

Operation and interface identities are independent of the public wrapper name, generation, executable bytes and deployment. A generated request carries a semantic pair; the selected authority resolves its installed catalog, lowers and checks the result. The dedicated Linked path uses local installed approval; shared/attached/delegated dynamic policy retains its own exact-grant contract. Requirements beyond the implemented Guest subset must be refused, not silently satisfied by advertised capability facts.

## Boundary rules for reading the older design

The current source graph is [02](diagrams/02_source_graph.md); Direct and Full are API/composition choices, not the former separate Direct/Worker/Managed Mix projects. Systemd-specific owned-provider material is retained as an alternative provider design (not the current Sub provider). The protobuf attached channel is distinct from PG2 serial stdio/IPC and from proposed PA1 inter-BEAM authority exchange. The design-only authority/jobs schemas remain separate from current serial contract copies. Broad language coverage, stream/callback/bulk transfer, concurrent sessions, stateless continuity, durable semantic jobs, compatible rolling upgrade and distributed authority are future or separately gated capabilities. See [qualification](qualification.md), not a design diagram, for what must be demonstrated.
