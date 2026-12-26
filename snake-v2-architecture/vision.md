# The BEAM as a platform for composing software ecosystems

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


[Architecture](README.md) · [Architecture decisions](decisions.md) · [Binding generation](20261219/generation.md) · [Execution](20261219/execution.md) · [Qualification](qualification.md)

**Thesis:** Decouple the choice of application runtime from the choice of library ecosystem. Make existing foreign software capabilities accessible to BEAM applications through industrialized binding generation and explicitly selected execution guarantees.

The [initial build](initial-build.md) tests this approach on selected Python and Rust operations. This document sets out the wider product direction and the evidence needed to justify expansion. Execution, admission, resource, custody and compatibility contracts remain in force as coverage grows.

## 1. The opportunity

A team should be able to choose Elixir and OTP for application architecture, concurrency, supervision, workflow, long-lived state and fault management without committing to reimplement every specialized capability in Elixir. Rust brings systems libraries and native platform access; Python brings scientific computing and machine learning; C and C++ bring established native libraries; Go, Zig and other ecosystems may offer further capabilities. The goal is to reuse those investments, not to make foreign code behave as if it were native BEAM code.

Existing NIFs, ports, services and language-specific bridges are useful and remain appropriate in many systems. The limitation is the repeated engineering required to move from a particular library to a usable, documented, deployable and operationally honest integration. Repeating that work for each library is expensive. Building a reusable compiler and execution substrate amortizes the recurring work across integrations.

Three levels of progress matter:

| Level | What changes | Success condition |
| --- | --- | --- |
| Reliable foreign execution | A foreign operation has a clear admission, settlement and lifetime contract. | A caller can distinguish non-dispatch, completion and uncertainty under real faults. |
| Industrialized integration | A bounded, reviewed foreign interface produces reproducible Elixir bindings, guest dispatch and documentation. | Most mechanical glue is generated or reused; custom code expresses actual domain semantics. |
| Ecosystem aggregation | New frontends and shared semantic adapters unlock families of libraries. | Integrating the next library is materially easier without weakening the previous contracts. |

The third level is the strategic objective. The first two are the enabling infrastructure. Library count by itself is not success: a catalogue of unqualified wrappers would create a maintenance burden rather than ecosystem leverage.

## 2. Distinct roles, one coherent application

```mermaid
flowchart TB
    R["Rust crates"] --> O["Language-specific observation and mapping"]
    P["Python packages"] --> O
    F["Future language frontends"] --> O
    O --> S["SnakeBridge reviewed semantic surface"]
    S --> C["Pure plan and paired emission"]
    C --> W["Documented Elixir bindings"]
    C --> A["Typed guest or native adapters"]
    H["BEAM host: OTP, application policy, workflows"] --> W
    W --> E["Snakepit operation and requirements"]
    H --> G["Host deployment evidence and grants"]
    G --> E
    E --> N["Reviewed embedded adapter"]
    E --> X["One-shot subprocess"]
    E --> Y["Persistent worker or pool"]
    E --> Z["Independent service"]
    A -. deploy to compatible profile .-> N
    A -. deploy to compatible profile .-> Y
    A -. deploy to compatible profile .-> Z
```

**SnakeBridge is the integration compiler.** It owns observation, language semantics, surface selection, operation contracts, native type mapping, emitted interfaces, and generated documentation and dispatch. Each language has its own evidence and semantics; shared planning and tooling do not impose a universal language ABI.

**Snakepit is the execution substrate.** It owns the neutral operation, requirements, request, causality and settlement vocabulary. The selected backend provides the actual effects and proves its applicable guarantees. Scheduling, session resources, streams, custody and durable jobs are separate facilities. An invoke-only backend does not acquire a session, worker identity or supervisor just to perform a copied call.

**The host application is the control plane.** It owns application state, orchestration, authorization, deployment selection and supervision. It chooses what runs, where, with which isolation and limits, and what to do when the result is unknown. A compatible interface, generated manifest or authenticated peer alone does not authorize execution. Foreign resources remain owned by their actual authorities.

The same application may coordinate a native Rust parser, a Python inference service and a supervised Windows observation process. It need not invent a bespoke RPC protocol and process manager for each. Nor should it force an in-process computation, a long-running stream and a durable job through the same lifecycle.

## 3. One semantic contract, multiple execution profiles

Deployment choice follows the operation's requirements and the actual workload; it is not a property of the generated wrapper's identity. A reviewed adapter may implement the same callable contract in more than one profile if each preserves its observable semantics and is separately approved.

| Workload | Candidate profile | What must remain explicit |
| --- | --- | --- |
| Small bounded Rust computation | Embedded NIF (future), or external invocation | Scheduler safety, allocation, native crash exposure; no mandatory framing or lease for an embedded call |
| Native workload requiring fault isolation | Isolated process with host-selected containment | A process boundary is not automatically a security sandbox; output, resources, dispatch and cessation must be bounded or reported honestly |
| Expensive initialization, ML model or foreign objects | Persistent worker, optional pool and scopes | Warm state, affinity, ownership, backpressure and publication |
| Long-lived device or observation feed | Independently qualified event producer | Credit, sequence, gaps, revocation and independent control progress |
| Existing service or specialized remote hardware | Authenticated service adapter | Service authority, compatible operation, network loss, no assumed OS custody |
| Accepted work that must outlive the caller | Durable job profile | Durable acceptance, identity, recovery, retention and unknown after ambiguous effects |

These are candidate deployments, not currently supported combinations. Moving from a subprocess to a NIF can increase blast radius; remote calls add network uncertainty; copying large values can dominate computation; a worker lease does not make native code cancellable. No automatic fallback, hidden retries, unqualified zero-copy claim or inferred cessation. Isolation, security policy and performance are separate questions. The goal is not to abolish physical trade-offs but to make them selectable, explicit and measurable without repeatedly rebuilding the integration layer.

## 4. Scale the integration factory, not the number of bespoke bridges

The scalable unit is a reviewed operation contract with reproducible inputs and a known execution profile. A library declaration selects a bounded upstream surface; an observer records evidence and uncertainty; the pure planner emits an auditable ledger; the emitters produce language-natural Elixir interfaces and typed adapters from the same approved contract. Generated documentation and qualification fixtures accompany them. Native compilers and independent native-language oracles remain the authority for actual types and behavior. See [generation](20261219/generation.md) for the current pipeline and identity model.

```mermaid
flowchart LR
    D["New library declaration"] --> I["Recorded inventory"]
    I --> P["Reviewed plan and coverage ledger"]
    P --> G["Immutable paired artifacts"]
    G --> Q["Compile and differential qualification"]
    Q --> R["Verified release and supported tuples"]
    Q -->|reusable gap| M["Shared frontend or adapter improvement"]
    M --> P
    Q -->|domain-specific gap| F["Reviewed facade or explicit exclusion"]
    F --> P
```

Each new integration should reveal whether a missing feature is a generalizable semantic pattern, a genuinely domain-specific adaptation or an unsupported contract. Implement reusable type and ownership mappings at the frontend or qualified data-plane boundary, not as special cases in Core. A handwritten facade is appropriate for concrete generic instantiations, borrowed lifetimes, platform handles, thread affinity, domain policy or restricted unsafe code. It is not a failure if it expresses real semantics; repeating protocol, serialization or supervision plumbing is the failure signal.

The preferred surface is a practical entry point, not an assertion of exhaustive discovery. The full surface accounts for every candidate within the observed scope, including exclusions and unresolved cases. Neither silently widens execution authorization. A generated function is not automatically a supported function; compiled, qualified and approved are separate facts.

Do not require a central integration service, universal package index, plugin registry, new runtime compiler, autonomous updater or second policy engine. Reuse ordinary source dependencies, pinned upstream manifests, existing build/review tooling and immutable generation artifacts. Catalogue discovery and distribution may evolve later without becoming a runtime dependency.

## 5. Rust-first expansion and multilingual leverage

Start with Rust as the first compiled frontend and Python as the established dynamic frontend. Both exercise the same neutral execution contract but have different native semantics. Rust qualification should move from owned scalar values to owned structured values and errors, then explicit resources and richer profiles. Use Cargo-resolved inputs and actual compilation; a syntactic inventory is not proof of public visibility or type compatibility.

The following library families are illustrative candidates, not endorsed dependencies or supported combinations. Choose exact releases, features, licenses, platforms and operations during implementation. Start with the smallest representative slice; no need to wrap every crate listed.

| Family | Example targets | Reusable pressure on the foundation |
| --- | --- | --- |
| Text, bytes and parsing | hex, regex, serde_json | Bytes versus text, bounded records, errors and optional values |
| Images and documents | image, selected document parsers | Structured results, size limits, borrowed data mapped to owned snapshots |
| Native desktop and OS | Glim, windows-rs through a facade | Platform affinity, OS handles, authorization, cleanup and real fault evidence |
| Search and indexing | Tantivy | Long-lived resources, update/query contracts, independent recovery semantics |
| Columnar data and analytics | Arrow, Polars, DataFusion | Large values, batching, schema and optional transfer profiles; do not force bulk buffers through unary copies |
| Audio and media | Symphonia, selected native pipelines | Streaming, backpressure, explicit loss and guest-local processing |
| Native numerical/ML | Candle, Burn | Device placement, expensive initialization, data movement and qualified native execution |
| Python scientific and AI | DSPy, NumPy, PyTorch, selected vLLM surfaces | Dynamic discovery, defaults/kwargs, state, resource affinity and separate hardware qualification |

Then select one additional frontend to test the abstraction, not to maximize language count. Candidates include a reviewed C ABI for C/C++, Zig or Go, or a pinned runtime for TypeScript. Each must demonstrate its own ownership, error, concurrency, build and ABI semantics; no promise of arbitrary C++ templates, Rust generics or runtime reflection. If a new language forces language-specific state into neutral Core or mandatory worker concepts into copied invocation, fix the boundary rather than adding a framework-wide special case.

## 6. Distribution and adoption

A developer should be able to start with a minimal direct integration and add management facilities as needed. A Rust-only consumer must not need Python tooling, gRPC, a pool or SQLite merely to compile or invoke an otherwise independent backend. A second dependency may choose Full without creating overlapping OTP module ownership. Canonical shared packages/assets and a detached mixed Direct/Full consumer are release requirements. Each reusable OTP application retains its canonical package identity.

A contribution should consist primarily of a pinned dependency declaration, bounded evidence and selection, any reviewed semantic facade, and meaningful native comparison/negative fixtures. Generation supplies the mechanical binding artifacts, docs, coverage ledger and identity evidence. Keep licenses, attribution, upstream links, exact build identities and supported profile tuples with distributed artifacts. Generated output can be distributed as ordinary source or approved native assets according to the qualified packaging profile. Do not equate integrity hashes with origin or authorize downloaded artifacts automatically.

For updates, compare per-operation contracts separately from generation and artifact changes. An unrelated export or prose edit does not inherently invalidate an existing operation's interface. A changed implementation requires appropriate deployment review even when the interface is unchanged. New versions and conflicting surfaces need explicit namespace and dependency resolution. Rebuilds and upstream changes do not silently migrate live scopes, jobs or authorities.

## 7. Roadmap: earn breadth by increasing reuse

The [current integration set](initial-build.md#run-the-generated-examples) exercises three upstream libraries per language alongside Markdown. The shared planner derives wrapper names and routes from observations. Build authors supply module boundaries and conversion choices. New libraries can reuse supported signatures. New value or lifetime semantics still need explicit compiler and guest support. The examples establish a linked unary subset. Broader coverage requires its own evidence.

Keep embedded CPython via Pythonx and Rust via Rustler deferred. A trial needs a concrete consumer, explicit trust in the native code, a separate approved installation and [evidence of real completion](execution-authority.md#placement-and-completion). Preserve the external route for any operation requiring process isolation.

| Stage | Deliverable | Exit evidence |
| --- | --- | --- |
| Foundation | Complete the existing invoke-only, Rust/Python copied-call, admission and causality slices | Existing P0–P4 and applicable B0–B5 gates; unsupported profiles remain blocked |
| First reusable cohort | Several unrelated Rust libraries plus existing Python cases; include an owned-value library, structured data/error case and one genuine facade | Shared planner, emitters and execution adapter; independent native oracle; ledger of generated versus manual work |
| Deployment independence | A compatible copied operation on two separately qualified execution profiles, including an external profile | Same operation and callable identities, separate deployment approval; refusal of incompatible isolation and no fake lifecycle |
| Application composition | A Glim observation workflow plus an unrelated document/analysis workload and a stateful Python operation in one OTP application | Bounded and independent lifecycles, scoped authority, recovery and honest failure; no per-library protocol or supervisor |
| Distribution | A detached mixed Direct/Full consumer and repeatable installed generated integrations | Canonical app/module/asset ownership, selected dependency closure and artifact provenance; ordinary compilation without observation |
| Expansion | Target a ten-library Rust cohort and one further frontend after the preceding gaps are understood | Demonstrated reduction in repetitive glue, recorded limitations and upgrade evidence; no new language-specific neutral contracts |

The ten-library cohort is an evaluation target, not a promise to support ten libraries in the first release. Use the existing [minimum acceptance suite](20261219/acceptance.md) for release claims and the [ecosystem qualification gates](qualification.md#x--ecosystem-scale-and-integration-economics) for later scale claims. Do not delay a narrow useful release while chasing breadth or every deployment option.

## 8. Measure the marginal cost of the next integration

For each cohort record the pinned library/feature/target tuple, selection scope, candidate counts, observed and unsupported reasons, selected/emitted/compiled/qualified counts and profile-specific exclusions. Count unique operation contracts, not aliases or repeated builds. Separate acquisition, reusable frontend work, reusable execution work, domain-facade work, library-specific glue, review/qualification effort and maintenance effort. Record human time by category and authored code changes separately from generated output. Include failed experiments rather than counting only easy successes. Compare against a bounded handwritten implementation of the same semantic slice or a recorded prior integration of equivalent complexity. Do not treat raw lines of generated code as value delivered.

Report build and runtime dependency closures, observation/build time, cold start, steady-state latency distributions, throughput, payload size, allocation/copy cost and queue/rejection behavior where applicable. Compare direct native execution and the selected backend on the same workload; distinguish semantic adapter overhead from transport, process initialization and scheduling. No universal performance target until representative baselines exist. Measure the minimal path and the managed path separately.

Repeat with a new library and an upstream upgrade. A healthy architecture reduces repeated transport, lifecycle, serialization and build plumbing while preserving the native contract. A new library that requires a new supervisor or wire protocol is a warning. A frontend that emits thousands of wrappers but cannot qualify their types, effects or ownership has not achieved scale. A large integration requiring custom data-plane code may still be a success if that work is reusable and its limitations are explicit.

The intended compounding effect is straightforward: reusable discovery and lowering improvements unlock more operations; more varied operations expose gaps; shared qualification improves confidence; lower marginal integration cost enables further contributions. This is an engineering hypothesis to test, not a prediction of automatic adoption or ecosystem dominance.

## 9. Guardrails for the long term

Preserve a minimal invoke-only spine; keep optional facilities optional. Keep language semantics out of neutral Core and host policy out of generated identity. Admit from trusted evidence and current grants, never from marketing labels or advertised capabilities. Protect scheduler health, resource ownership and causal truth; do not hide uncertainty behind retries or backend substitution. Avoid new protocols and runtime machinery when existing ones suffice. Publish only qualified combinations and explicit coverage. The decisive measure is whether the next foreign capability is easier to integrate, review, operate and maintain without weakening any existing guarantee.

**The ambition:** make choosing the BEAM no longer mean choosing against the rest of the software world's library ecosystems. SnakeBridge makes integrations scalable; Snakepit makes their execution composable; OTP remains the architectural foundation of the application.

## Architectural scaling commitments

The [foundational refinement](20261219/foundations.md) operationalizes the vision: one semantic compiler plan, operation-bound execution authority, resource lifetime domains, explicit frontend adapters, independent data planes and composable generated packages. Count shared mapping improvements, recipe work, native facade work and upgrade review separately. The next library should benefit from all prior shared improvements, not introduce a new protocol or private compiler. Treat hypothetical Rust analytics, image, native platform and additional-language profiles as evaluation scenarios, not support claims.
