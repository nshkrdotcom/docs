# Architectural decisions

These are the settled decisions for review. Their rationale is here; exact data fields, callbacks and transitions are in the source. The repository guides define operational semantics. No historical proposal overrides this design merely because it came later in an archive.

## 1. A portable invocation contract precedes orchestration

The common boundary is `Core.Executor`: invoke an operation or manage a resource scope against a portable `Target`. A target names an authority, selector and optional owner placement. A composition resolves it to a `Core.Service`; that effect-local service may be an endpoint, pool or consumer implementation. An endpoint accepts a `Core.Binding` for communication. None of those behaviours performs I/O in Core.

This three-port distinction is intentional. Removing Executor would expose a local server address to Bridge. Removing Service would couple resolution to one pool implementation. Removing Binding would couple the worker's lifecycle and concurrency authority to gRPC. They are behaviours in an existing project, not three projects or generic plugin registries. Selection policy is another small behaviour inside Pool because changing a ranking function does not require replacing the coordinator.

Direct calls allocate no pool or resource scope. A network session still authenticates the endpoint's authority. Several direct workers are just several independent endpoints selected by the host. A pool adds bounded admission and selection over those endpoints. Network transport and pooling are independent choices.

Sources: `0200_architecture_requirements.md`; `0210_distributed_architecture_reset.md`; `0220_mix_composition_and_rebuild_spec.md`; `snake20261128.zip::snake/historical_designs/03_snakepit_decomposition/snakepit_rearch/03_pool_layer.md`.

## 2. Eight source projects earn their dependency costs

The proposed eight component/composition boundaries survive review. Reducing that count merges demonstrably different consumer closures; increasing it now would introduce mostly administrative edges. Tooling roots and acceptance fixtures are counted separately.

| Project | Independent use and forbidden coupling | Cost accepted |
|---|---|---|
| Pit Core | Pure execution/identity/value modelling; thin caller contracts. No OTP effect, language or transport implementation. | Small named type modules and one pure reducer; no external dependency or supervisor. |
| Pit Worker | Standalone direct endpoint with a supplied binding; optional owned lifecycle. No Pool, gRPC or Python dependency. | One source build for effect ownership; Systemd stays a provider module here because it adds no library dependency or independently released role. |
| Pit gRPC | A real network binding, usable by a supplied endpoint implementation. No scheduler or language dispatch. | Transport dependencies and wire qualification are confined here. |
| Pit Pool | Scheduling over supplied executor targets. No Worker or gRPC dependency. | Pure model plus one coordinator; no second authoritative scope/resource table. |
| Pit composition | Initial local authority resolution and explicit topology/supervision. | Selects all four components; owns defaults and the only host integration. |
| Bridge Runtime | Python lowering and guest object semantics over Core and an injected executor. | Python guest assets live with their semantic owner; no compiler, pool, Worker or gRPC source dependency. |
| Bridge Compiler | Validate observations, plan and emit bindings without Python, files, runtime or transport. | Rich immutable semantic model; no external dependencies. |
| Bridge composition | Defaults, launch profile, observer/build effects, concrete Python gRPC entry point. | Brings Runtime and Compiler together for the initial product; explicit tools do not become normal compiler hooks. |

There are **10 architecture Mix projects** including the two tooling roots, and **12 `mix.exs` files in the delivered repositories** including Bridge's two acceptance fixtures. Fixture projects are consumers that prove composition; they are not production components, discovery roots or new products.

The price of ordinary source projects is additional dependency resolution/build directories, repeated compilation of shared Core in isolated consumers, more entry points and cross-repository path coordination. Blitz schedules these existing commands and provides its documented isolation. We do not hide the price in one shared mutable cache or a custom umbrella. Core and Compiler remain cheap dependency-free checks. Integration tests occur once at their actual boundary instead of every leaf starting Python.

There is no separate config, telemetry, generic serialization, session-manager, language-SPI, lifecycle-store or distributed-routing Mix project. Those mechanisms either have one present owner, share an existing closure, or are not implemented. A third shared-contract package would also create another release and version edge without a third consumer independent of Pit.

Sources: `snake20261127.zip::snakepit_bridge_slop_report/0006_why_decompose.md`; `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/01_c_snakebridge_dependency_analysis.md`; `med_fabric-20261128-112000(1).zip::build_support/workspace.exs`; `med_fabric-20261128-112000(1).zip::build_support/weld.exs`.

## 3. Source, runtime and deployment boundaries are different

| View | Before Weld | After Weld |
|---|---|---|
| Logical | Core contracts, endpoint authority, optional scheduling, transport, Python semantics, compiler | Unchanged. |
| Source/dependencies | Five Pit projects, three Bridge projects, two tooling roots; Bridge Runtime → Pit Core | Two flat products. Bridge → Pit once. Internal component `.app` identities disappear. |
| Runtime/supervision | Host explicitly starts `Snakepit.Runtime`; endpoint/pool/custodian/session processes are selected by configuration | Same child topology and authority boundaries. Installing an artifact does not start a Python fleet. |
| Deployment | One BEAM host plus local or networked guests; optional explicit observer process at build time | Same. A product is not a machine or a supervisor. |

The initial source host that wants Bridge's default executor includes Pit's composition explicitly. Bridge's source composition does not pull it transitively into the runtime's Core-only closure. The published Bridge product intentionally depends on the full Pit product. A compiler-only source build is lean; installing the flat Bridge Hex product is not. Future thin artifacts are possible from the existing source graph, but would be new publication decisions with real compatibility/qualification costs.

Two products retain the existing names `snakepit` and `snakebridge`. Their internal source projects are not independently published. The candidate Mix metadata is `1.0.0`; it is an ordinary unpublished package identity, with no compatibility promise to the attached codebases. No migration façade, alternate namespace or historical branch branding is included.

## 4. Cross-repository ownership is singular

Snakepit owns the neutral types and protocol. SnakeBridge owns Python interpretation, reflection, lowering and object tables. Pit never imports Bridge. Bridge does not copy Pit modules or protocol assets. The Python channel's language binding is checked against the `.proto` owned in Pit; a cross-language generated binding is not another owner of the contract.

Weld's supplied schema 2 canonical dependency declaration cannot rename the native app `:snakepit_core` into `:snakepit`. A Hex package alias preserves the dependency app and therefore does not solve that problem. The smallest explicit correction is a build mode in Bridge Runtime's Mix file: source mode uses the sibling Core path; publication mode uses an ordinary versioned `:snakepit` dependency before Weld probes the graph. The wrapper selects that mode, separates root tooling caches, and the projected-product guard rejects a remaining mode selector, source dependency, private app dependency or copied Pit module. Actual environment propagation through Weld's isolated probes and baseline is **unqualified here**, not assumed from the wrapper.

The dependency diamond in a consumer with direct Pit and Bridge dependencies resolves to the same Pit app and version. Detached path and signed-candidate Hex fixtures check application identities, module locations and private assets. The path fixture explicitly replaces the candidate Hex coordinate with its detached path and verifies the candidate version. The signed-Hex fixture uses ordinary version constraints without an override; a conflicting version remains an error. No extra contract package or private release train is introduced to make the diagram look symmetric.

Sources: `weld_guides.zip::guides/manifest_reference.md`; `weld_guides.zip::guides/consumer_repo_integration.md`; `0220_mix_composition_and_rebuild_spec.md`.

## 5. The process tree follows lost authority

The initial composition has a Registry and dependent children under `rest_for_one`. Children are endpoints/owned pairs and pools under `one_for_one`. An owned endpoint and its custodian form a `one_for_all` pair. The pair is earned because either authority's failure invalidates their joint claim. Pools are siblings: their queue can be lost without destroying healthy guest resources.

An endpoint owns one active attempt, current guest session/incarnation, and scope → caller-monitor associations. Its supervised dispatch task isolates blocking communication, not Python execution. The gRPC Session owns a channel and lease renewal independently of a long invocation. A pool owns only queued jobs and its reservations; the endpoint remains final admission authority when direct callers or other pools compete. There is no process per scope, handle, immutable record or generated binding.

The guest owns one strong-reference table, serial semantic execution and exclusive session admission. It stages new handles until whole-frame validation succeeds; after publication, delivery loss remains unknown. Owner descriptors and request outcomes do not prove physical memory reclamation. OS resource bounds belong to the workload owner.

For owned workloads, launch intent is persisted before creation. Cold startup reconciles explicit `lifecycle_stores`, independent of desired worker configuration. Removing the last desired worker must not remove its recovery inventory. A store declaration remains until its recorded workloads are positively retired; no implementation can discover an intentionally omitted, unknown store path. Receipt loss and endpoint connection failure retain custody rather than dropping the process obligation. Attached workers have no such OS authority.

Ordinary runtime shutdown makes bounded best-effort owned reclamation; an abrupt death or exhausted shutdown budget is recovered from durable records. A terminate callback is never proof that descendants are gone. The concrete Systemd provider supplies a containment identity, immutable intent and positive absence/population evidence under stated host assumptions. Its real-host guarantees still need qualification.

Sources: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/03-otp-state.md`; `snake20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md`; `med_ex-20261128-112000(1).zip::extensions/med_ex_opus/README.md`.

## 6. Uncertainty is a result category, not a cleanup policy

`rejected`, `completed` and `unknown` depend on dispatch/result evidence. Cleanup depends separately on ownership. A local timeout cannot justify replay or an OS kill against someone else's service. A lost pool can make a result unknown while an endpoint remains alive. Closing a socket can leave Python executing. New incarnation evidence invalidates old handles; it does not reconstruct their contents.

The initial endpoint is serial. The initial pool does not cache health or automatically retry another worker. These choices remove hybrid capacity authorities, speculative replay and “thread count means throughput” assumptions. They trade throughput/automatic recovery for an auditable admission rule. An in-process binding or concurrent guest would need to advertise and enforce a different capability profile; no prototype silently claims it.

A capability is a joint execution guarantee, not a marketing flag. This profile supports unary operations, explicit resources and pull cursors. It does not advertise host callbacks, push streams, durable jobs, resumable sessions or zero-copy sharing. Each requires additional authority and lifetime semantics; adding them to a method list would not implement those guarantees.

Sources: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md` (F08–F15); `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/06-findings.md` (R-10–R-13); `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/03_b_resource_lifecycle_design.md`.

## 7. Locality-independent data does not require distributed machinery

Core is deterministic and owns no mutable state. Its reducers take immutable state and explicit events; effect shells provide identity and time. `node` is optional owner placement, defaulted by the initial composition to `:local`. It is not the Python host address. The initial executor explicitly rejects other owner placements while its local endpoints can reach network guests now.

Remaining durations cross boundaries; absolute monotonic readings do not. Traces retain root identity across generated/dynamic calls, pooling, gRPC, guest execution and failures. Trace, request, attempt, session, owner and incarnation IDs are distinct. Tracing does not authorize or deduplicate execution.

A future management executor must translate trusted local caller metadata into authenticated remote owner sessions, preserve scope fencing and unknown outcomes, and supply its own placement/failure detection. The core representation is ready for that work. There is no distributed Registry, consensus system, replicated object heap or membership service hidden in this monolith.

Sources: `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/snakepit_refactor_nexus/0007_state_consensus_isolation.md`; `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/elixir_py/0240_claude.md`; `0210_distributed_architecture_reset.md`.

## 8. Binding generation is a pure compiler surrounded by explicit tools

Bridge's pure compiler retains signature uncertainty, overload alternatives, descriptor binding, omission/default distinctions, raw documentation and provenance. A single plan owns names, paths and exports. The generated base ABI uses explicit context, positional list, kwargs map and optional receiver. It delegates to the same runtime path as dynamic calls. Convenience arities are not allowed to erase valid Python calls.

Observation runs explicitly in a bounded subprocess. Environment evidence is recorded, including unknowns; it does not install dependencies or attest a future runtime. Generation writes a new immutable directory and commits a manifest last. A consumer verifies and selects one directory as ordinary source. This removes the need for writer locks, stale-lock recovery, mutable current pointers, automatic stale-file deletion and compile-time discovery.

Existing ecosystem functionality remains outside these repositories: environment provisioning, model/data registries, Nx graphs/backends, GPU placement, user authorization, tracing exporters and cluster coordination. The execution boundary can carry domain operations without implementing those platforms again. A managed service with its own adequate client does not need Snakepit solely to acquire another wrapper.

Sources: `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/03-compiler-generation.md`; `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/06-findings.md`; `snake20261128.zip::snake/historical_designs/02_joint_rebuild/ecosystem_research/DECISION_MATRIX.md`; `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/0410_python_provider_and_snakebridge_strategy.md`.
