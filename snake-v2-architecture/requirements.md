# Requirements reconciled against the design evidence

**Traceability rule.** The original 44-requirement disposition and C01–C12 correction requirements are preserved. Historical falsification criteria and proposed requirements are not passing tests. The [current implementation crosswalk](implementation-status.md) maps every C requirement and remediation work package to the delivered source, unresolved obligations and acceptance work. No requirement is waived to match a partial skeleton.

This is the architecture requirements ledger. It fixes contract boundaries, not a feature completion checklist. **Selected** identifies a required architectural provision; **implementation-phase** identifies functionality to build within it; **conditional** identifies a future negotiated profile. A selected requirement need not be fully implemented by an architectural skeleton. [Validation](validation.md) separately records the evidence. The retained `implementation-plan/` contains feature migration/buildout work; the integrated skeleton remediation plan implements the corrections below.

## Initial scope and correction requirements

| Requirement | Selected architectural expression | Decision |
| --- | --- | --- |
| Direct worker, several managed workers, optional named pool or custom selector | Portable Executor and Service; same generated/dynamic invocation contract | D-01, D-06 |
| Local and remote guests from the initial composition | Authenticated gRPC; local authority placement separate from guest network location | D-01, D-15 |
| Independently managed guest | Attached endpoint, exclusive guest lease, no inferred OS kill authority | D-07, D-09 |
| Verified owned worker | Explicit Systemd provider and durable custody; portable development via attachment | D-09 |
| Independent source boundaries | Five Pit and five Bridge product components; no leaf external deps in Core/Worker/Pool; pure Compiler | D-02 |
| Two public Hex products | Fixed authored graph; explicit publication stage; real flat Weld manifests | D-04 |
| Host application owns OTP supervision | Explicit Runtime options, symbolic resolver reference, no autonomous Bridge tree | D-05 |
| Portable identity, trace and deadlines | Bounded types, duration budgets, fenced session and resource identity | D-01, D-07, D-15 |
| Greenfield names, centralized explicit configuration | Same owning-schema/default/validation/precedence convention per product; no legacy aliases or ambient product config | D-03 |
| Evidence of source, projected and consumer forms | Distinct native/source, real transport and actual projection/consumer checks; not architecture gaps when unrun | [Validation](validation.md) |

## Consolidated 44-requirement disposition

The IDs below preserve the coverage of the architectural review, without treating expected skeleton incompleteness as a design defect. The decision identifiers link to the final contracts in [decisions.md](decisions.md). The implementation column is a boundary and ownership note, not a second implementation plan. Confidence refers to the architectural disposition, not a probability of successful code execution.

| ID | Requirement | Locked provision / owner | Confidence |
| --- | --- | --- | ---: |
| E01 | Shared Python environment contract | Env Spec/Evidence/Resolution, independent providers and explicit plans; D-03, D-10 | 98% |
| E02 | Usable local deployment | Explicit Systemd verified custody or external attachment; no weaker owned fallback; D-09 | 98% |
| E03 | Setup/status/doctor | Env/host tools, explicit effects; implementation-phase | 96% |
| E04 | Independent guest deployment | Canonical Python source assembly, installed/bundled launch; D-04 | 96% |
| E05 | Observation/runtime compatibility | Host-controlled generation/fence approval, not hardcoded platform; D-10 | 98% |
| W01 | Eligibility-aware scheduling | Structural-only subscription cache, Endpoint final admission; D-06 | 97% |
| W02 | Session loss vs readiness | Fenced binding loss notification and independent settlement; D-07 | 99% |
| W03 | Workload requirements | Bounded neutral matching, profile/labels/facts, approved fences; D-06 | 96% |
| W04 | Workload readiness/warmup | Configured warmup in existing endpoint attempt machinery; D-07 | 96% |
| W05 | Drain/recycling/replacement/cohorts | Endpoint drain and cleanup route; further policies implementation-phase; D-08, D-09 | 95% |
| W06 | Bounded ingress/isolation | Request/value/frame/queue budgets; richer policy within existing owners; D-06 | 96% |
| W07 | Pool sharing policy | Disjoint default, explicit opt-in; D-06 | 95% |
| W08 | Safe failure policy/batch | Only proven non-dispatch unscoped reselection; further safe policies within Pool/composition; D-06 | 95% |
| N01 | Trust profiles/authorization | Trusted reflective vs constrained named service; D-11 | 98% |
| N02 | Negotiated capabilities | Versioned neutral schema, exact semantic namespace enforcement; D-07 | 96% |
| N03 | Guest adapter extension | One Guest authority, registered adapters; D-11 | 97% |
| P01 | Native descriptor/callable taxonomy | Observer/Compiler receiver binding evidence, existing ABI; D-13 | 99% |
| P02 | Awaitable semantics | Initial managed synchronous activity refusal, ownership-aware cleanup; D-12, C06 | 98% |
| P03 | Cursor terminal semantics | Invalidate after irreversible advancement/encoding failure; D-12 | 99% |
| P04 | Copied value coverage | Existing neutral tagged extensions; further Python values within Runtime/Guest; D-12 | 97% |
| P05 | Copy/ref/materialization policy | Context result control, separate literal kwargs; D-12 | 96% |
| P06 | Lexical resource scope ergonomics | Existing scoped ownership; helpers implementation-phase; D-08, D-12 | 96% |
| P07 | Context managers | Explicit guest-side lifetime semantics within Runtime/Guest; implementation-phase | 92% |
| P08 | Structured foreign errors | Existing completed error/outcome contract; richer details within Guest/Runtime; D-12 | 96% |
| P09 | Object protocol operations | Explicit versioned operations; implementation-phase | 91% |
| P10 | Application Python helpers | Declared packages/registered operations, same invocation authority; D-10, D-11 | 95% |
| G01 | Availability and missing policy | Normalized failure facts, strict/optional omission/stub allowance; D-13 | 98% |
| G02 | Multi-source signature evidence | Provenance and alternatives retained; acquisition extensions in Observer; D-13 | 96% |
| G03 | Discovery/coverage | Explicit selection over recorded data; richer discovery implementation-phase | 96% |
| G04 | Idiomatic wrappers | Faithful `/3` and `/4` ABI and one Plan; conveniences implementation-phase | 95% |
| G05 | Typespecs/docs/discovery metadata | Pure plan projections, no new runtime registry; implementation-phase | 95% |
| G06 | Generation identity/namespace | Compiler identity, canonical plan/options, immutable output and reserved names; D-13 | 97% |
| G07 | Independent observation/build tooling | New Observer component with direct Build relocation; D-02 | 95% |
| G08 | Versioned binding ABI | Explicit descriptor ABI 2 and shared data contract, no extra app; D-13 | 98% |
| O01 | Derived telemetry/status | Synchronous injected sink, direct composition dependency; D-14 | 98% |
| O02 | Causal traces/deadline profiles | Existing portable trace/budget contract, workflows implementation-phase; D-15 | 96% |
| O03 | Recovery inventory/store fencing | Exclusive lifetime authority, namespace, read-only inventory; D-09 | 99% |
| O04 | Script/isolated test topologies | Restart-stable symbolic Runtime.Ref; helpers within composition; D-05 | 99% |
| F01 | Push and bidirectional streams | Conditional; explicit flow control/lifetime required | 94% |
| F02 | Reverse callbacks | Conditional; authority, reentrancy and revocation required | 95% |
| F03 | Concurrent/free-threaded guests | Conditional; negotiated distinct execution profile | 96% |
| F04 | Embedded/alternative binding | Conditional; existing Binding seam, distinct containment | 95% |
| F05 | Bulk/zero-copy | Conditional data plane, no false sharing guarantee | 95% |
| F06 | Durable/distributed/resumable work | Separate future authority/acceptance contract; not implicit in initial profile | 98% |

Additional owner override: **centralized standardized explicit configuration, zero required product-specific environment variables** (D-03, D-04). Existing project-specific environment selectors for publication, consumers, remote and owned integration must not return. Standard tooling and necessary child-only external process configuration are explicitly distinguished from product configuration.

## Owner-adjudicated correction requirements (additional, not a renumbering)

These are selected provisions. Initial realization is required unless the row expressly identifies a conditional expansion. No confidence percentages are assigned to unexecuted tests.

| ID | Contract / acceptance boundary | Decision / existing requirements |
| --- | --- | --- |
| C01 | Guest-side/recovery authority retains unsafe incarnation across host restart. Replacement default; clean handoff and qualified recovery possible only with positive proof. | D-05, D-07; W02, O03, F06 |
| C02 | Separate settlement/delivery; preallocated operation/resource correlation; unresolved publication retires session. Future granular recovery not a ledger now. | D-07, D-08; W08, P06, F06 |
| C03 | Revoke failed resource; preserve failure, no implicit arbitrary cleanup replay; bounded retry-safe recovery only with evidence. | D-07, D-12; P03, P07 |
| C04 | Authenticate executing peer as exact owned launch; no readiness if relation missing. | D-09; E02, O03 |
| C05 | Atomic versioned custody record, original identity, compatible updates, fail-closed unknown formats and positive retirement; case-specific migration later. | D-09, D-15; O03 |
| C06 | Ordered Python dict/kwargs, exact supported domains, explicit unsupported values/activities, managed/raw separation and scaled differential testing. | D-11, D-12; P01–P10 |
| C07 | Canonical configuration ownership and validation, explicit precedence/lifetime, per-instance isolation, safe diagnostics, no nonexistent policy switches. | D-03; E01, O04 |
| C08 | Versioned interoperable tagged-body, capability and semantic contracts; closed shapes, limits, negotiated matrix and actual BEAM↔Python fixtures. | D-01, D-04, D-06, D-07; N02, G08 |
| C09 | Operation-aware advisory routing, separate request/attempt/selection identities and proven non-dispatch, bounded ingress/control progress. | D-06, D-07, D-14; W01, W06, W08, O02 |
| C10 | Volatile operational action vs host desired policy; drain/exclusion/retirement cannot bypass resource/custody authority. | D-05, D-08, D-09; W05, O03 |
| C11 | Semantic identity/artifact/provenance/approval separation; manifest verification ≠ authenticity; actual import evidence; tested independent artifacts. | D-04, D-10, D-13; E04, E05, G06–G08 |
| C12 | One Observer implementation, one resource/admission owner, subtractive refactors and trust-aware telemetry. | D-02, D-11, D-13, D-14; G07, O01 |

See [Configuration standard](configuration.md), [Evolution contracts](evolution-contracts.md), and [Validation](validation.md) for exact policy and acceptance boundaries.

## Runtime audit falsification criteria

Historical finding identifiers in this table originate in `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md`. A design fails the criterion if it recreates the described ambiguity, even if its code looks smaller.

| Findings | Preserved guarantee and structural response | Evidence boundary |
|---|---|---|
| F01, F07, F12: identities and late events | Authority epoch, guest incarnation, request and attempt identities have separate roles. Matching terminal settlement is required; stale events cannot revive authority. Durable containment identity is independent of a Registry PID. | Core/Endpoint/Lifecycle tests; actual host-death recovery unqualified. |
| F02, F03: cleanup and excessive kill scope | Reclamation records survive failure and are never removed on a mere stop attempt. Reclaim the exact original containment unit/receipt only with valid exclusive custody; namespace units by store identity. Attached workers have no OS kill path. No best-effort provider can claim positive reclamation. | Concrete provider evidence checks and opt-in host gate; a killed Elixir task is not proof. |
| F04, F13: affinity and duplicated session caches | Endpoint owns scope authority; affinity derives from the scope identity. No separate authoritative pool affinity table or Bridge session manager. | Endpoint/Pool contracts and pool-restart integration fixture. |
| F05, F06: stranded work and retry | Bounded supervised dispatch, explicit start results, no uncertain-call retry. Failed owned endpoint startup retains its custodian; receipt loss retains recovery obligation. | Deterministic startup/failure specifications; native execution open. |
| F08, F09: two capacity authorities and nominal threading | Serial guest/endpoint admission is explicit. A pool reservation is only that coordinator's logical claim. Fenced structural observations and bounded unscoped non-dispatch reselection do not create a second authority. No advertised threaded throughput or shared physical-capacity counter. | Direct-versus-pool tests and leased guest execution; throughput not benchmarked. |
| F10: insecure deserialization | TLS and token authentication, exact versioned operation and resource authorization, tagged bounded values, no pickle/ETF/peer atom creation on runtime wire, no remote plaintext opt-out. | Codec/authentication tests plus real TLS gate; network gate unrun. |
| F11, F14: timeout, cancellation and cessation | Separate outcome from eligibility and reclamation. Unknown after possible dispatch; no automatic replay. Pull cursor close/exhaustion has an explicit lifetime. | Endpoint, guest and lease tests; no claim to interrupt arbitrary Python/native code. |
| F15: divergent unary/stream paths | One operation/resource/value envelope and one semantic invocation path. Push streaming is not advertised. | Common guest/wire contracts; push streams deferred. |
| F16: owner restarts | Restart dependents when Registry authority is lost; couple owned endpoint/custodian; isolate pool restart from resources. | Actual supervisor specs and restart tests, not a prose-only tree. |
| F17: proxy tests | Separate deterministic pure tests, real BEAM public-caller fixtures, real host reclamation and product consumers. Missing prerequisites produce blocked qualification. | Validation report marks every unrun lane. |
| F18, F19: config, packaging and compatibility | Validate explicit topology before effects; fixed authored source graph and isolated publication adaptation; tooling outside products; no legacy branches. | Native/package consumers still required; greenfield eliminates migration machinery. |

These criteria are also grounded in `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakepit/03-otp-state.md`, `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakepit/04-scheduling.md`, `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakepit/05-python-transport-debt.md` and `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakepit/07-assurance.md`. They preserve the demonstrated properties, not the old registry/reaper/queue implementation.

## Bridge audit falsification criteria

Historical identifiers here originate in `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakebridge/06-findings.md`.

| Findings | Preserved guarantee and design response |
|---|---|
| R-01–R-05, R-14 | One endpoint owns local caller/scope association; one guest owns Python strong references. No independent Bridge session manager, global reference mirror or unsupervised registry. Release and invoke use the same target/scope routing. |
| R-06–R-09 | Exact scope identity, no prefix deletion, no eviction of live/new handles, fully tagged maps, and recursive handle preflight before Python hashing/imports. Staged exports commit only after whole-frame validation. |
| R-10–R-11 | Explicit pull cursors with exhaustion/close cleanup and terminal invalidation after advancement followed by encoding failure; no unowned push-stream task or implicit Enumerable lifetime. |
| R-12–R-13 | Host callbacks are deferred. A callback method without nesting, reentry, cancellation and deadlock semantics would recreate these failures. |
| B-01–B-03, B-07 | Immutable new generation, complete manifest last, explicit verification/selection. No mutable current pointer, writer locks, stale-lock recovery, compile-time generation or application-env mutation. |
| B-04–B-06 | One plan owns selection/names/paths/exports. Verify exact file set, hashes and observed exports. Record environment/observer/module evidence and unknowns; canonical compiler, input, options, plan and ABI identity; changed inputs invalidate the generation. Host compatibility approval remains separate from observation provenance. |
| I-01–I-06 | Distinguish None, missing and unknown; retain descriptor binding and separate overloads; no receiver-by-spelling or arbitrary repr/default execution. Observer acquires selected runtime evidence; supplied qualified stub alternatives remain distinct. Missing, import-error and inspection-error states do not imply callable shape; strict required selection is the default. |
| G-01–G-06 | One faithful base ABI with separate context, positionals, kwargs and optional receiver. One plan determines arities/names/source/export expectations. Literal documentation is escaped; class construction calls the actual class. |
| D-01–D-04 | One observation model, one neutral value representation, one runtime invocation path. No old adapter/alias family; precision cannot exceed evidence. |
| E-01–E-03 | Invalid runtime controls fail explicitly; generated and dynamic calls share validation/outcomes; dependency/product assumptions are checked by actual consumer fixtures rather than existence tests. |
| T-01 | Contract tests target observable tables, outcomes and identities. Python probes are not represented as Elixir/gRPC/Weld qualification. |

Further anchors: `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakebridge/03-compiler-generation.md`; `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakebridge/04-runtime-lifecycle.md`; `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/snakebridge/08-compatibility-end-state.md`. Compatibility investigations inform semantic coverage; their migration obligations are rejected for this greenfield work.

## Historical proposals reconciled by motivation

| Literature family | Retained or reinterpreted motivation | Deferred or rejected mechanism |
|---|---|---|
| Runtime bootstrap, service and attachment modes | Owned and attached deployment are first-class; one protocol reaches local and remote guests. Lifecycle and communication are separate authorities. | Reject requiring every call to originate in a local pool or inferring launch authority from an endpoint. Independently deployable guest packaging is selected for a real deployment boundary, not to mirror Mix components. |
| Worker job queue modes | Explicit request identity, admission, budgets and unknown outcomes. | Durable jobs/result storage are deferred because synchronous invocation cannot promise durable acceptance or recovery. |
| Earlier decompositions | Pool-free endpoint, transport-independent contract, separate generator/runtime, source closures selected by composition. | Reject a release per internal concern and behaviours that each claim execution/capacity/cleanup authority. |
| Elixir control-plane studies | Keep execution authority and domain orchestration separate; preserve causal and resource identity. | Global actor placement, consensus, replicated heap recovery and a universal resource ledger are deferred. Membership does not prove cessation. |
| API/max-coverage/typed-binding proposals | Rich evidence model, exact Python argument semantics, bound receiver semantics, honest unknown signatures and docs. | Compile-what-you-use scanning, longest-overload selection, type-guessed call shapes and exaggerated coverage claims are rejected. Signature-shaped convenience APIs and automatic stub acquisition are deferred. |
| Alternative runtimes and NIF proposals | Separate language semantics, transport and lifetime capabilities; avoid unportable pointers and false equivalence claims. | Additional Rust/NIF/in-process implementation, Python-to-Elixir migration compiler, universal ODL and GPU tensor compiler are deferred or rejected as initial scope. Shared-VM native faults need a distinct fault-domain decision. |
| Ecosystem/model-serving proposals | Reuse existing execution owners, numerical stacks, service clients, environment managers and tracing systems where they already own a problem. | No model registry, tensor IR, GPU placement service, inference scheduler, MIME platform, cluster framework or environment installer in Core. Env owns explicit interpreter resolution and preparation plans outside Core. |
| Med ponchos and release examples | Tooling-only root where appropriate, ordinary source projects, explicit ownership, real detached consumers and deliberate publication closures. | Their project counts, clinical types, multiple release artifacts and specific provider mix are not copied. |
| Blitz and Weld | Blitz runs native source commands; Weld follows the actual graph and qualifies real artifacts. | No custom fake projector, unsupported schema key, tooling runtime leak, or “one root means one selected project” assumption. The real Weld wrapper operates on an explicit isolated publication stage. |

Archive-qualified anchors for each row:

- Bootstrap/service/attachment: `snake-designDocs-20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/03_owned_runtime_bootstrap.md`, `snake-designDocs-20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/04_rpc_service_mode.md`, `snake-designDocs-20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/05_attach_agent_mode.md`.
- Jobs/protocol: `snake-designDocs-20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/06_worker_job_queue_mode.md`, `snake-designDocs-20261128.zip::snake/historical_designs/01_snakepit_next_gen/new_snakepit_arch/07_language_agnostic_protocol.md`.
- Decomposition: `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/0006_why_decompose.md`, `snake-designDocs-20261127.zip::snakepit_bridge_slop_report/0007_improved_from_interative_critiques_gemini_final.md`, `snake-designDocs-20261128.zip::snake/historical_designs/03_snakepit_decomposition/snakepit_rearch/00_overview.md`.
- Control plane: `snake-designDocs-20261128.zip::snake/historical_designs/04_elixir_control_plane/ELIXIR_CONTROL_PLANE.md`, `snake-designDocs-20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/snakepit_refactor_nexus/0007_state_consensus_isolation.md`, `snake-designDocs-20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/snakepit_refactor_nexus/0011_The_Nucleus_Architecture.md`.
- API/codegen: `snake-designDocs-20261128.zip::snake/historical_designs/05_snakebridge_api_and_codegen/max_coverage_plan/00_INDEX.md`, `snake-designDocs-20261128.zip::snake/historical_designs/05_snakebridge_api_and_codegen/vllm_snakepit_adrs/0001-compile-what-you-use-ux.md`.
- Alternative runtimes: `snake-designDocs-20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/02_a_transport_behaviour_design.md`, `snake-designDocs-20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/03_b_resource_lifecycle_design.md`, `snake-designDocs-20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/elixir_py/0240_claude.md`.
- Ecosystem: `snake-designDocs-20261128.zip::snake/historical_designs/02_joint_rebuild/ecosystem_research/DECISION_MATRIX.md`, `snake-designDocs-20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/0410_python_provider_and_snakebridge_strategy.md`.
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
| Production observability exporter | Deferred integration | Injected standard synchronous Telemetry and trace propagation are the initial boundary; exporter state is not execution truth. |

The original independence addendum asks for genuine language/transport independence and rich semantic evidence. That motivation is retained. The initial concrete implementation remains CPython over gRPC plus deterministic contract doubles. Two real languages across two real bindings are **not validated**, and no universal pluggability claim is made. Another language must demonstrate its own semantics and lifetime profile; another binding must enforce the same guarantees or explicitly negotiate different ones.


## Provenance and review coverage

The historical corpus supplied the original failure criteria and alternative designs. The inherited source ledger recorded 160 historical design/audit files plus other correction and tooling material. The current refresh preserves those historical records, but does not claim to have reread every historical document or reverified unavailable material. The November 27/28 archives, exact original RFC snapshots, consolidated decision material, independent reviewer report and six subsequent critiques informed the revised contracts. `sources.json` identifies the available inputs by exact archive hashes; `evidence/source_inventory.json` identifies the two revised delivered skeleton snapshots by file hash. Older source layouts and source/publication mode descriptions are historical only. The documents in this directory are sufficient to review the selected architecture; no historical file is required to resolve the design. The separate implementation-phase docset may be added alongside this directory by the maintainer.
