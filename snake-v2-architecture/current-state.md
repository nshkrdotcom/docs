# Current source baseline and design status

**Source reconciliation · 27 December 2026, published integration and active workspace update.** This page and the **Current source** panels in the [diagram atlas](diagrams/README.md) identify the actual source composition. The remaining specifications are normative design contracts, not a claim that all profiles are implemented or qualified. Where a broader or older profile is described, its scope is identified. Do not use a proposed diagram as a deployment recipe.

| Repository | Consumer source revision | Role |
| --- | --- | --- |
| SnakeBridge | `8d9760f8ed25c3fba15b4121ad6dba6a750762eb` | Binding compiler, language semantics, launch preparation and generated client runtime |
| Snakepit | `88f7b8a317446c4f16a90b1b4dd1a998187ce11b` | Neutral execution contracts, serial Guest, optional scheduling and composition |
| Sub | `717a48162adf3e3a0a590d8e0f102fa707735ae0` | Native process custody and bounded transport, selected by an adapter |

Both development hosts use a detached sibling `sub_pinned` for Snake consumers. Active Sub development can advance independently. The [evidence ledger](#qualified-development-evidence) records checks by revision. Earlier runs describe their original inputs.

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
| Sub (external dependency) | `core/sub_core`, `apps/sub`, `apps/sub_ind`, `integration/combined` | `integration/ind_only`, `integration/port_only`, `apps/sub/test_fixtures/boundary` | None |

Future projects may retain and run their own standalone tests; active dependencies, shared tests, CI, formatting and analysis must not select them. Neutral Endpoint and session contracts stay active without gRPC. No active Python SDK gRPC extra or Protobuf fixture operation remains. Promotion requires review of an implemented integration, not simply a successful isolated suite. See [working method](working-method.md) and [qualification](qualification.md).

## Current execution profiles

| Profile | Status and actual composition |
| --- | --- |
| Borrowed executor | Core contract; `snakebridge_runtime` can use an explicitly injected `Core.Executor.invoke/3` without a worker or native custody. The selected backend must provide its own guarantees. |
| Linked serial stdio | Main source path. `SnakeBridge.Direct` resolves a pinned deployment; `Snakepit.Direct.start_link/2` calls `Snakepit.Sub.Binding.launch/2`; `Worker.Guest` owns one serial gate and an asynchronous Sub session. Null guest TTL, no lease renewal. Source consumer asserts two additional BEAM processes and one Port per client, above the started-app baseline. Native guardian and guest are additional OS processes. No Pit Runtime Registry or Pool is required. |
| Local IPC | Explicit `channel: {:local, helper_path}` for local guests. `snakepit-local` binds a kernel-verified peer over Linux abstract sockets or Windows named pipes. It adds a helper process and Port, not a different executor. Stdio handles bootstrap; the ordinary guest frames cross IPC. Separate live/fault gate; no automatic replay or reconnect. Not a remote-agent carrier. |
| Local Independent | `snakepit_sub_ind` / `SubInd` plus a private intent record and renewable custody. Same `Worker.Guest` and generated API. Reported development evidence includes controller loss/reclaim. Reclaim is management cleanup, not resumption, old-handle revival or automatic call replay. |
| Remote Independent | Authenticated native agent, approved target profile, same serial PG2 guest protocol. SubInd handles the network custody route; no BEAM or Pit execution authority on the target is required. Earlier forward-route and Windows-loopback evidence is retained for its original inputs only. At the current pins, authenticated agent recovery was verified on WSL loopback only. Cross-host routes need separate qualification. |
| Full facade, `pool: false` | `SnakeBridge.start_link/1` explicitly delegates to Direct; it adds no scheduler or runtime registry. The API rejects `pool: true` and does not implicitly select `pool: false`. |
| Fixed-member pool | Current explicit composition: start ready endpoints independently, obtain `member/1` descriptors, start `Snakepit.Pool` with `members:`, use its context with Bridge. `integration/contracts/full.exs` covers two members, calls, scoped resources, and pinned reuse after stopping the pool. One coordinator, the same endpoint gate, caller executes selected route. No automatic provisioning; wider scheduling/managed pool qualification remains open. |
| Named Runtime / attached Endpoint | Active `snakepit_runtime` composition and `Worker.Endpoint` contracts and owning tests. Registry, service resolution, and lifecycle-provider seams are present. They are not the generated Direct Guest tree. End-to-end attached gRPC is future work, not an active transport. Owned generic Runtime providers and full attached qualification are distinct from Direct. |
| Attached gRPC (future) | `extensions/snakepit_grpc` is a separate client Mix project with standalone tests and Protobuf projections; it is not selected by Blitz, used by active cross-project tests, or shipped with a compatible Python/Rust server. |
| Durable jobs (future) | `extensions/snakepit_jobs` has a private SQLite copied-value implementation (`jobs_v2`) and standalone tests; it is excluded from active QC and dependencies. Principal-bound `DurableIntent` submission explicitly defers. Schema-5 job design, runner and network authority guarantees are not an active product profile. |
| Remote BEAM authority, concurrent/streaming/embedded profiles | Contract seams and design work, not the exercised generated baseline. No distributed scheduler, live-handle migration, transparent recovery or generic exactly-once execution. |

## Generated example surface

The [six scenarios](initial-build.md#run-the-generated-examples) exercise generated Python and Rust APIs for Markdown, JSON, compression and pixels. Each language shares one prepared export table across its basic, concurrent and media cases. The [binding diagram](diagrams/06_configuration_environment_and_generation.md#current-source--reviewed-binding-and-target-release) traces preparation and the [guest diagram](diagrams/07_guest_semantics_and_trust.md#current-source--selected-linked-semantic-paths) traces dispatch.

| Host choice | Source composition | Evidence boundary |
| --- | --- | --- |
| Borrowed client | `snakebridge_examples` in the `client` environment compiles generated source against `snakebridge_runtime` and `snakepit_core` | Compilation and filtered dependency tree. The host must supply an approved executor. |
| Linked or local Independent | Same generated Python and Rust APIs with the selected custody adapter | Basic, concurrent and media cases on both hosts |
| Both providers | Two explicit contexts in one VM | Both renderers compared across providers. Media ran separately under each provider. |

The examples are qualification consumers. Bridge `examples/libraries.json` supplies module scope and conversion choices. `examples/generate.exs` and `mix snakebridge.bind` use the same linked frontend. The only local Rust API in `examples/rust/src/lib.rs` renders Markdown. The other six libraries supply their own declarations. Rebuild and reseal after changing bindings.

## Actual authority and source landmarks

Paths below are relative to the named repository. These are source references, not new dependencies or executable instructions.

| Boundary | Source |
| --- | --- |
| Public pinned API / deployment verification | Bridge `apps/snakebridge/lib/snake_bridge.ex`, `snake_bridge/direct.ex`, `snake_bridge/launch.ex` |
| Caller semantics | Bridge `core/snakebridge_runtime/lib/snake_bridge/{context,runtime,authority,python,rust,result}.ex`; `Context` defaults to `Request.default_budget_ms()` (5,000 ms, max 24 h). Generated linked wrappers project `{:ok, value}` / typed errors; `_outcome` exposes the receipt. |
| Immutable binding build | Bridge `core/snakebridge_compiler/lib/snake_bridge/compiler/`; `tools/snakebridge_observer/lib/snake_bridge/{observer,build,cargo}.ex`; `tools/snakebridge_observer/lib/linked.ex`; `integration/contracts/{generate,prepare}.exs` |
| Neutral data and decisions | Pit `core/snakepit_core/lib/snakepit/core/`; `snakepit/inbox.ex` is explicitly effectful bounded ETS/alias infrastructure in the same package, not a pure reducer. |
| Actual serial execution | Pit `core/snakepit/lib/snakepit_direct.ex`, `snakepit/worker/guest.ex`, `snakepit/worker/guest/state.ex`, `snakepit/worker/publication.ex`, `snakepit/custody.ex`. Guest is the effectful Executor; State is the deterministic reducer. `Worker.Endpoint` is a separate attached/generic path. |
| Current guest wire | Pit `core/snakepit/lib/snakepit/core/{frame,framing,guest_message}.ex`, `contracts/{pit-core.schema.json,pit-guest.schema.json,frame-vectors.json}`, Python and native SDKs. `Frame` lives in Worker package, not neutral Core. |
| Custody adapters | Pit `extensions/snakepit_sub/lib/snakepit/sub/binding.ex` and `extensions/snakepit_sub_ind/lib/snakepit/{sub/independent,intent}.ex`; `guides/custody_port.md`. `Snakepit.Managed.Intent` is a module in the Independent adapter, not a separate Mix package. |
| Optional active composition | Pit `core/snakepit_pool/lib/snakepit/pool.ex`, `pool/model.ex`; `core/snakepit_runtime/lib/snakepit/{runtime,executor}.ex`. |
| Future extensions | Pit `extensions/snakepit_grpc/priv/proto/` and `extensions/snakepit_jobs/lib/snakepit/jobs.ex`; independent development projects, not live-stack dependencies. |
| Native custody | Sub `apps/sub`, `apps/sub_ind`, `core/sub_core`, `native/direct`, `native/independent`, `README.md` and `docs/maintenance.md`. Direct follows the original VM; Independent uses private namespace, original identity, and renewable custody. Linux root-only is Sub's generic default, but the Snakepit linked adapter requires supported process-group containment on Linux, Windows Job on Windows. Escaped descendants are outside the group guarantee. |
| Consumer evidence | Bridge `examples/README.md`, `guides/direct.md`, `guides/contract_development.md`, `integration/contracts/{live,full,measure,independent,denials}.exs`; Pit `integration/contracts`, `guides/{architecture,direct,composition_and_packaging,custody_port}.md`. |

## Qualified development evidence

27 December · Bridge 8d9760f, Pit 88f7b8a and Sub 717a481. Use matching Sub controller and agent builds. Both WSL and development-signed Windows passed Pit CI (143 including three properties), Bridge CI (52), 40 Bridge integration cases, six workloads on each of four local routes and mixed-provider calls. Recovery after a controller halt covered both live takeover and already-settled records for both languages. Cancellation before START returned no acquired scope on both hosts and the original prepare could not be repeated. See [recovery decisions](20261219/custody.md#reclaim-versus-resume).

WSL authenticated loopback additionally covered identity and profile denials, lost START replies, stale epoch rejection, service loss after one observed effect, and terminal inspection after retiring the namespace for launches. The agent census showed two retained records and zero locked sessions, residents, charged bytes and unlocked debt. This exercise used ephemeral certificates and fresh private namespaces. The previous helper's namespace returned build_mismatch. Keep its original installation available for outstanding work.

27 December · Bridge b6f1c22 and Pit 9b4d92f with Sub 26693f3. Both WSL and development-signed Windows passed both project CI runs, native tests, 40 Bridge contract cases and 604 cross-language frame cases at seed 41. All six workloads passed on each of the four local routes. A string of 1,048,568 bytes plus a signed zero fits exactly. One additional byte yields rejection on input or a completed conversion failure on decode. Both guests remained usable. Both hosts ran pooled calls and recovered Independent guests after a controller halt following renewal 2. The recovered records reported cancelled roots under group containment on WSL and strong containment on Windows. These records do not establish provider termination.

The [onboarding workflow](initial-build.md) was exercised on both hosts with html.unescape and statrs erf. A separate WSL compile used only generated modules, Bridge Runtime and Pit Core under Elixir 1.18.4 and OTP 28.5. Local source builds and a detached client compile leave independent package distribution, authorized remote execution and installation after revocation unqualified at these revisions.

27 December · Bridge 060cdc9 and Pit 7e77212. Root runs passed on WSL and native Windows (Pit 142 including three properties, Bridge 52), along with native tests. Both hosts ran six cases over linked and local Independent custody, each with stdio and local relay. The media cases include a depth-32 map, full-size escaped input, signed JSON, crop coordinates and pixel checks. Windows also ran 36 linked and generation checks. Earlier remote evidence remains revision-specific. No new remote, crash or production installation guarantee follows from the local runs.

The returned records distinguish new execution from applicable earlier results. The inspected source has the following local development evidence; none of these rows is a claim of all-profile or public release qualification.

| Return | Observed scope and disposition |
| --- | --- |
| Bridge be9c760 · Pit 4f64ce9 | Both hosts generated Python and Rust examples and passed eight generation cases with one excluded. WSL verified a stale second plan leaves all seven outputs unchanged. The comparison includes unresolved imports, selection, limits and binding changes even with stable public names. |
| Bridge ac8ea69 | Both hosts passed direct Python and Rust media runs. Signed JSON token failures completed and the same guests accepted the valid exponent control. |
| Bridge 35a8e53 · Pit 4f64ce9 | Both hosts passed 27 linked cases including local faults. Pit now withdraws admission before replying to stop. Shared provider command and custody decisions preserve separate Direct and Independent authority. |
| 004a–006 | Strict Credo, whole-stack Dialyzer, local/native tests, integrations, documentation and external custody qualification passed after correcting validation and ledger persistence in the custody dependency. Round 006 reconciled 72/72 selected local gates per host, including carried-forward applicable evidence. |
| 007–007a | Explicit Snakepit and SnakeBridge workspace checks passed on both hosts. |
| 008–009 | All five detached consumer modes executed on Windows and WSL; the external custody release boundary was corrected to avoid an unselected-provider dependency. Original namespace retirement was verified, and 12 Windows / 10 WSL closeout gates passed. |
| 010 | 19 selected gates passed on each host: active workspace CI, dependency checks, strict scoped Credo, production Dialyzer, owning docs, affected generation tests, offline Python synchronization and sealed-profile verification. The final publication receipts match all six checkouts to their live `origin/main` branches at the time of the run. Unaffected native and live checks retain their earlier input-specific evidence. |
| Post-010 · bindings | Bridge `2861336` and `c9cdfd8` added the integrations and bounded Rust observation. Across this series each host passed 83 Python tests, seven native Rust tests, 39 contract cases including slow and local tags, live 1/2/8-client calls, Full with pooling disabled and a two-member Pool. The observer refinement reproduced the same Rust exports and wrapper before the crate rename. |
| Linked remediation · Bridge 539f896, docs 11bd859, Pit b73faff | WSL and development-signed Windows passed 52 Bridge and 140 Pit workspace checks, Python suites (34/31/18), native tests and Clippy, contracts (35 passed, four relay cases excluded), production live and Full including pools. Both hosts passed six Linked and six local Independent cases and both mixed renderers. Pinned CLI output matched runner wrappers and Rust source. Client-only compilation used Runtime and Pit Core. |
| Additional WSL evidence | A scratch build compiled combined flate2 reader namespaces with public names disambiguated. A changed defining source and changed native extension under unchanged initializers each failed Python startup. These checks cover selected modules after trusted imports. |
| Public namespace discovery · be981c8 | Both hosts passed the same local scenarios, client compilation, workspace CI, dependency checks, Rust tests, Clippy and pinned generation. The selected namespaces yielded 308 Rust declarations. Four additional flate2 operations used the existing reader policy. The Python inventory remained at 89. |
| Linked discovery · 479170d | Windows and WSL passed Bridge workspace CI, dependency boundaries, pinned CLI generation, client-only compilation, six Linked and six local Independent cases and both mixed-provider renderers. Rust dispatch compiled against locked dependencies. The module inventory contains 89 Python candidates and 33 Rust declarations. These counts apply to the selected modules only. |
| Post-010 · earlier workspace | At Bridge a0a5e19, each host passed 51 Bridge and 140 Pit workspace checks, dependency boundary checks, six Linked and six local Independent scenarios, two mixed-provider renderer cases and client-only compilation. The final rename changed the Rust origin. Earlier detached and authenticated deployment evidence retains its original pins. |

The five detached local source/release consumers (runtime-only, Direct, Independent, both providers and pooled Independent) passed on both hosts in rounds 008–009. Those runs predate the new example releases. Signed package-registry installation/publication is outside the current development scope; Windows native development signing remains required. No future gRPC/Protobuf or Jobs gate belongs to ordinary QC. Prior authenticated route evidence, the unqualified reverse route and the historical unresolved original custody intent remain separate obligations. Do not infer current hosted CI completion from the local publication receipts.

## Identity and preparation

The current linked preparation publishes an exact three-file release directory (`manifest.json`, `wrapper.ex`, `exports.json`). The release manifest uses integer schema 1 and binds the target, executable hash, environment/SDK inventory and file hashes. Its exact-byte SHA-256 is the deployment pin. The export-table SHA-256 is the release identity. A separate trusted installation binding carries local launcher/environment paths; those paths do not determine the portable deployment pin. Generic compiler `generation/2` manifests are a different build artifact. Neither is proof of publisher trust. `Launch.profile/3` selects a pinned prepared local profile and validates it through `Launch.resolve/1`. Direct resolves the profile again before acquisition; remote resolution checks supplied portable evidence rather than the actual remote installation. Local executable and SDK checks are not whole-environment attestation. The linked Python guest imports the selected module before checking its source or executable digest; import effects may already have occurred. Remote selection does not independently attest the target installation; the approved agent profile must bind actual target evidence. The host must approve the selected artifacts and target.

Operation and interface identities are independent of the public wrapper name, generation, executable bytes and deployment. A generated request carries a semantic pair; the selected authority resolves its installed catalog, lowers and checks the result. The dedicated Linked path uses local installed approval; shared/attached/delegated dynamic policy retains its own exact-grant contract. Requirements beyond the implemented Guest subset must be refused, not silently satisfied by advertised capability facts.

## Current validation and lease details

`Core.Value.decode/2` returns the value from its bounded wire traversal; it no longer walks successfully decoded data a second time. Independent outgoing and semantic validation remain at their own trust boundaries. Current PG2, Core and the 92-vector source corpus are unchanged from the copied contract files in this docset.

Independent serial admission requires the remaining budget plus a positive reserve to fit strictly within one conservative joint native/guest grant. Lease defaults to 30,000 ms (3,000–300,000); reserve defaults to 500 ms and must be smaller than the TTL. Refresh can occupy the same lane and must recheck suitability against the original hard lifetime. A due timer is not processed expiry, and a guest's pre-commit lease check does not guarantee atomic completion by the deadline or roll back foreign effects. Native termination, settlement and cleanup remain independent evidence.

## Boundary rules for reading the older design

The current source graph is [02](diagrams/02_source_graph.md); Direct and Full are API/composition choices, not the former separate Direct/Worker/Managed Mix projects. Systemd-specific owned-provider material is retained as an alternative provider design (not the current Sub provider). The future standalone protobuf attached channel is excluded from active QC and distinct from PG2 serial stdio/IPC and from proposed PA1 inter-BEAM authority exchange. The design-only authority/jobs schemas remain separate from current serial contract copies. Broad language coverage, stream/callback/bulk transfer, concurrent sessions, stateless continuity, durable semantic jobs, compatible rolling upgrade and distributed authority are future or separately gated capabilities. See [qualification](qualification.md), not a design diagram, for what must be demonstrated.
