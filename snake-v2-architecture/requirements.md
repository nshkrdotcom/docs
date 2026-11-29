# Requirements reconciled against the literature

The correction documents and the user's current instructions establish scope. The archives supply motivations, counterexamples and alternatives. Existing source supplies concrete behavior to examine, not a layout or compatibility contract to preserve. The attached chat log was reviewed as failure evidence: local-pool-only execution, deferred networking, nominal Weld composition and isolated probes were material architectural mistakes.

**Retained** means part of this architecture; it does not imply the corresponding native gate ran. **Reinterpreted** preserves a motivation with another mechanism. **Deferred** identifies a real capability outside the initial profile. **Rejected** identifies a proposed mechanism or promise that this design does not adopt. Validation status is separate in [validation.md](validation.md).

## Initial scope and correction requirements

| Requirement | Disposition | Authoritative expression |
|---|---|---|
| Same binding reaches a direct worker, several explicitly managed workers and named pools | Retained | Core Executor/Service; composition targets; Bridge Runtime; real public-call fixtures. |
| Local and remote Python in the initial monolith | Retained | TCP gRPC client/server, TLS/authentication, explicit remote fixture; optional `node` concerns the Elixir owner only. |
| Independently managed guest without local kill authority | Retained | Attached endpoint policy and guest session lease; lifecycle provider absent. |
| Default local owned worker | Retained with explicit host profile | Worker.Owned plus real Systemd provider; durable intent, bounded command control and positive reclamation evidence. Other OS providers are not silently simulated. |
| Optional/replacement pooler and per-pool settings | Retained | Pool depends only on Core; `implementation` and pure `policy` are distinct substitutions; multiple pools are siblings. |
| Pure Pit core and pure Bridge core | Retained | Core and Compiler have no dependencies or effects; immutable reducers/models are allowed. Bridge Python lowering is pure within Runtime. |
| Real source composition and two products | Retained | Five Pit plus three Bridge projects; tooling-only roots; actual flat Weld manifests. Two fixture Mix projects are counted separately. |
| Cross-repo Core → published Pit mapping | Reinterpreted | Explicit source/publication dependency mode; no duplicate Core or unsupported Weld identity rename. Real probe propagation remains unqualified. |
| Portable placement, deadlines and tracing | Retained | Core target/identity/trace types, duration budgets, explicit `:local` tie-off, no serialized local process addresses. |
| Host application owns supervision | Retained | Explicit Snakepit.Runtime child; no autonomous Bridge process tree or module-load startup. |
| Compile and prove source, welded and ordinary downstream forms | Retained as required evidence; blocked here | Real commands, projection guards and detached/path/Hex consumers are delivered. No passing native result is claimed. |
| Greenfield names and no backward compatibility | Retained | Plain product/component names; no compatibility facade, old protocol, legacy env aliases or branch branding. |

Sources: `0200_architecture_requirements.md`; `0210_distributed_architecture_reset.md`; `0220_mix_composition_and_rebuild_spec.md`; `Pasted text(20261129-003928).txt`.

## Runtime audit falsification criteria

All finding identifiers in this table refer to `snake20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md`. A design fails the criterion if it recreates the described ambiguity, even if its code looks smaller.

| Findings | Preserved guarantee and structural response | Evidence boundary |
|---|---|---|
| F01, F07, F12: identities and late events | Authority epoch, guest incarnation, request and attempt identities have separate roles. Matching terminal settlement is required; stale events cannot revive authority. Durable containment identity is independent of a Registry PID. | Core/Endpoint/Lifecycle tests; actual host-death recovery unqualified. |
| F02, F03: cleanup and excessive kill scope | Reclamation records survive failure and are never removed on a mere stop attempt. Reclaim the exact original containment unit/receipt. Attached workers have no OS kill path. | Concrete provider evidence checks and opt-in host gate; a killed Elixir task is not proof. |
| F04, F13: affinity and duplicated session caches | Endpoint owns scope authority; affinity derives from the scope identity. No separate authoritative pool affinity table or Bridge session manager. | Endpoint/Pool contracts and pool-restart integration fixture. |
| F05, F06: stranded work and retry | Bounded supervised dispatch, explicit start results, no uncertain-call retry. Failed owned endpoint startup retains its custodian; receipt loss retains recovery obligation. | Deterministic startup/failure specifications; native execution open. |
| F08, F09: two capacity authorities and nominal threading | Serial guest/endpoint admission is explicit. A pool reservation is only that coordinator's logical claim. No advertised threaded throughput or shared physical-capacity counter. | Direct-versus-pool tests and leased guest execution; throughput not benchmarked. |
| F10: insecure deserialization | TLS and token authentication, tagged bounded values, no pickle/ETF/peer atom creation on runtime wire, no remote plaintext opt-out. | Codec/authentication tests plus real TLS gate; network gate unrun. |
| F11, F14: timeout, cancellation and cessation | Separate outcome from eligibility and reclamation. Unknown after possible dispatch; no automatic replay. Pull cursor close/exhaustion has an explicit lifetime. | Endpoint, guest and lease tests; no claim to interrupt arbitrary Python/native code. |
| F15: divergent unary/stream paths | One operation/resource/value envelope and one semantic invocation path. Push streaming is not advertised. | Common guest/wire contracts; push streams deferred. |
| F16: owner restarts | Restart dependents when Registry authority is lost; couple owned endpoint/custodian; isolate pool restart from resources. | Actual supervisor specs and restart tests, not a prose-only tree. |
| F17: proxy tests | Separate deterministic pure tests, real BEAM public-caller fixtures, real host reclamation and product consumers. Missing prerequisites produce blocked qualification. | Validation report marks every unrun lane. |
| F18, F19: config, packaging and compatibility | Validate explicit topology before effects; one source/publication choice; tooling outside products; no legacy branches. | Native/package consumers still required; greenfield eliminates migration machinery. |

These criteria are also grounded in `snake20261127.zip::snakepit_bridge_slop_report/snakepit/03-otp-state.md`, `snake20261127.zip::snakepit_bridge_slop_report/snakepit/04-scheduling.md`, `snake20261127.zip::snakepit_bridge_slop_report/snakepit/05-python-transport-debt.md` and `snake20261127.zip::snakepit_bridge_slop_report/snakepit/07-assurance.md`. They preserve the demonstrated properties, not the old registry/reaper/queue implementation.

## Bridge audit falsification criteria

All identifiers here refer to `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/06-findings.md`.

| Findings | Preserved guarantee and design response |
|---|---|
| R-01–R-05, R-14 | One endpoint owns local caller/scope association; one guest owns Python strong references. No independent Bridge session manager, global reference mirror or unsupervised registry. Release and invoke use the same target/scope routing. |
| R-06–R-09 | Exact scope identity, no prefix deletion, no eviction of live/new handles, fully tagged maps, and recursive handle preflight before Python hashing/imports. Staged exports commit only after whole-frame validation. |
| R-10–R-11 | Explicit pull cursors with exhaustion/close cleanup; no unowned push-stream task or implicit Enumerable lifetime. |
| R-12–R-13 | Host callbacks are deferred. A callback method without nesting, reentry, cancellation and deadlock semantics would recreate these failures. |
| B-01–B-03, B-07 | Immutable new generation, complete manifest last, explicit verification/selection. No mutable current pointer, writer locks, stale-lock recovery, compile-time generation or application-env mutation. |
| B-04–B-06 | One plan owns selection/names/paths/exports. Verify exact file set, hashes and observed exports. Record environment/observer/module evidence and unknowns; changed observation/selection context invalidates the generation. |
| I-01–I-06 | Distinguish None, missing and unknown; retain descriptor binding and separate overloads; no receiver-by-spelling or arbitrary repr/default execution. Observer acquires selected runtime evidence; supplied qualified stub alternatives remain distinct. |
| G-01–G-06 | One faithful base ABI with separate context, positionals, kwargs and optional receiver. One plan determines arities/names/source/export expectations. Literal documentation is escaped; class construction calls the actual class. |
| D-01–D-04 | One observation model, one neutral value representation, one runtime invocation path. No old adapter/alias family; precision cannot exceed evidence. |
| E-01–E-03 | Invalid runtime controls fail explicitly; generated and dynamic calls share validation/outcomes; dependency/product assumptions are checked by actual consumer fixtures rather than existence tests. |
| T-01 | Contract tests target observable tables, outcomes and identities. Python probes are not represented as Elixir/gRPC/Weld qualification. |

Further anchors: `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/03-compiler-generation.md`; `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/04-runtime-lifecycle.md`; `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/08-compatibility-end-state.md`. Compatibility investigations inform semantic coverage; their migration obligations are rejected for this greenfield work.

## Historical proposals reconciled by motivation

| Literature family | Retained or reinterpreted motivation | Deferred or rejected mechanism |
|---|---|---|
| Runtime bootstrap, service and attachment modes | Owned and attached deployment are first-class; one protocol reaches local and remote guests. Lifecycle and communication are separate authorities. | Reject requiring every call to originate in a local pool, inferring launch authority from an endpoint, or shipping an extra Python package solely to mirror a diagram. |
| Worker job queue modes | Explicit request identity, admission, budgets and unknown outcomes. | Durable jobs/result storage are deferred because synchronous invocation cannot promise durable acceptance or recovery. |
| Earlier decompositions | Pool-free endpoint, transport-independent contract, separate generator/runtime, source closures selected by composition. | Reject a release per internal concern and behaviours that each claim execution/capacity/cleanup authority. |
| Elixir control-plane studies | Keep execution authority and domain orchestration separate; preserve causal and resource identity. | Global actor placement, consensus, replicated heap recovery and a universal resource ledger are deferred. Membership does not prove cessation. |
| API/max-coverage/typed-binding proposals | Rich evidence model, exact Python argument semantics, bound receiver semantics, honest unknown signatures and docs. | Compile-what-you-use scanning, longest-overload selection, type-guessed call shapes and exaggerated coverage claims are rejected. Signature-shaped convenience APIs and automatic stub acquisition are deferred. |
| Alternative runtimes and NIF proposals | Separate language semantics, transport and lifetime capabilities; avoid unportable pointers and false equivalence claims. | Additional Rust/NIF/in-process implementation, Python-to-Elixir migration compiler, universal ODL and GPU tensor compiler are deferred or rejected as initial scope. Shared-VM native faults need a distinct fault-domain decision. |
| Ecosystem/model-serving proposals | Reuse existing execution owners, numerical stacks, service clients, environment managers and tracing systems where they already own a problem. | No model registry, tensor IR, GPU placement service, inference scheduler, MIME platform, cluster framework or environment installer in Core. |
| Med ponchos and release examples | Tooling-only root where appropriate, ordinary source projects, explicit ownership, real detached consumers and deliberate publication closures. | Their project counts, clinical types, multiple release artifacts and specific provider mix are not copied. |
| Blitz and Weld | Blitz runs native source commands; Weld follows the actual graph and qualifies real artifacts. | No custom fake projector, unsupported schema key, tooling runtime leak, or “one root means one selected project” assumption. |

Archive-qualified anchors for each row:

- Bootstrap/service/attachment: `snake20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/03_owned_runtime_bootstrap.md`, `snake20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/04_rpc_service_mode.md`, `snake20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/05_attach_agent_mode.md`.
- Jobs/protocol: `snake20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/06_worker_job_queue_mode.md`, `snake20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/07_language_agnostic_protocol.md`.
- Decomposition: `snake20261127.zip::snakepit_bridge_slop_report/0006_why_decompose.md`, `snake20261127.zip::snakepit_bridge_slop_report/0007_improved_from_interative_critiques_gemini_final.md`, `snake20261128.zip::snake/historical_designs/03_snakepit_decomposition/snakepit_rearch/00_overview.md`.
- Control plane: `snake20261128.zip::snake/historical_designs/04_elixir_control_plane/ELIXIR_CONTROL_PLANE.md`, `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/snakepit_refactor_nexus/0007_state_consensus_isolation.md`, `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/snakepit_refactor_nexus/0011_The_Nucleus_Architecture.md`.
- API/codegen: `snake20261128.zip::snake/historical_designs/05_snakebridge_api_and_codegen/max_coverage_plan/00_INDEX.md`, `snake20261128.zip::snake/historical_designs/05_snakebridge_api_and_codegen/vllm_snakepit_adrs/0001-compile-what-you-use-ux.md`.
- Alternative runtimes: `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/02_a_transport_behaviour_design.md`, `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/03_b_resource_lifecycle_design.md`, `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/elixir_py/0240_claude.md`.
- Ecosystem: `snake20261128.zip::snake/historical_designs/02_joint_rebuild/ecosystem_research/DECISION_MATRIX.md`, `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/0410_python_provider_and_snakebridge_strategy.md`.
- Ponchos/tooling: `med_ex-20261128-112000(1).zip::build_support/composition.exs`, `med_fabric-20261128-112000(1).zip::build_support/workspace.exs`, `weld_guides.zip::guides/manifest_reference.md`, `guides_blitz.zip::guides/downstream_integration.md`.

## Capability limits that remain explicit

| Capability | Initial decision | Why a smaller honest contract is preferable |
|---|---|---|
| Host callbacks and reentrant guest calls | Deferred | Needs direction-specific admission, nesting/deadlock limits, owner lifetime and cancellation semantics. |
| Push streaming | Deferred; pull cursor operations included | Requires demand/credit and producer lifetime guarantees beyond unary framing. |
| Shared memory, DLPack, zero-copy GPU resources | Deferred | Locality, synchronization, exporter lifetime and crash recovery differ from copied bytes and scoped object handles. |
| Same-incarnation session resume after unknown | Deferred | Reconnected transport is not evidence of quiescence or safe resource authority. |
| Durable jobs, exactly-once invocation, automatic failover/replay | Not promised | External side effects and arbitrary Python heaps cannot be reconstructed from a request/trace ID. |
| Multi-BEAM placement and scheduler replication | Deferred at Executor/composition | Optional placement and portable identities are retained; membership, authentication and fencing mechanisms are not selected prematurely. |
| Embedded/NIF execution or concurrent Python profile | Deferred | Requires explicit crash-domain and concurrency guarantees, not another flag on the current serial network profile. |
| Full library coverage and convenience-shaped generated APIs | Deferred | Current faithful container ABI preserves legal calls while observations retain uncertainty. |
| Production observability exporter | Deferred integration | Trace propagation is present; exporter state is not execution truth. |

The original independence addendum (`0002(8).md`) asks for genuine language/transport independence and rich semantic evidence. That motivation is retained. The initial concrete implementation remains CPython over gRPC plus deterministic contract doubles. Two real languages across two real bindings are **not validated**, and no universal pluggability claim is made. Another language must demonstrate its own semantics and lifetime profile; another binding must enforce the same guarantees or explicitly negotiate different ones.

## Review coverage

The full historical set comprises 160 files: 36 audit/critique files in `snake20261127.zip` and 124 design files in `snake20261128.zip`. All have recorded full-text review coverage from the supplied corpus; their conclusions were reconciled again against the correction documents, not copied as authority. Current implementation snapshots were examined with targeted/assisted source and test review, not claimed as a new exhaustive line-by-line audit. The tooling guides and Med examples were also examined.

`sources.json` is a compact archive-qualified inventory with hashes and topic/disposition anchors. It preserves provenance without duplicating the historical proposals into this design. The three correction documents and complete supplied chat log have separate current review records. The authoritative design is these skeletons and guides; the older analysis files are not shipped as competing recommendations.
