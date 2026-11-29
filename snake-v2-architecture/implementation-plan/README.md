# Snakepit & SnakeBridge — Implementation-phase plan

This companion is the feature and migration backlog after skeleton remediation and qualification. The integrated [remediation plan](../remediation-plan/README.md) takes precedence for incomplete source contracts. The [implementation status](../implementation-status.md) records the source-level corrections in the remediated repositories and the open R00–R16 obligations. The normative decisions define the ten-component dependency graph and execution, ownership, configuration, compiler and guest contracts. Implement functionality in those owners; do not reintroduce legacy duplicate authorities. Where a feature has an initial implementation in the skeleton, this backlog covers operational buildout, polish, semantic expansion or migration. Do not infer native compilation or readiness from authored source.

## Read in this order

1. [Environment, workers and services](01-environment-workers-and-services.md) — E/W/N requirements.
2. [Python semantics and generation](02-python-semantics-and-generation.md) — P/G requirements.
3. [Operations and legacy migration](03-operations-and-legacy-migration.md) — O requirements, feature-by-feature destination and concrete legacy starting points.
4. [Conditional extension profiles](04-conditional-extension-profiles.md) — F requirements and explicit deferments.

## Implementation sequence

- Prepare usable explicit local and attached deployment, environment/doctor/setup tooling, compatibility approvals and guest packaging. Build from the resolved interpreter; never install on compile or startup.
- Flesh out warmup, model state, pool policies, drain/recycling, bounded ingress, recovery/status and script/ExUnit conveniences. Recover algorithms and tests, not old authority stores.
- Expand Python copied values, exception presentation, lexical scopes, context managers, explicit object operations, helper packages and bounded cursor ergonomics. Preserve outcomes and transactional resource publication.
- Recover native/stub/docs evidence, explicit discovery/selection, coverage, idiomatic wrappers, documentation and typespecs from one Plan. Keep pure Compiler and effectful Observer separate.
- Finish diagnostic, workflow and telemetry helpers. Consider conditional extension profiles only on concrete workload need and their stated authority/lifetime prerequisites.

## Owner constraints (apply to every item)

```text
Pit: Core <- Worker, Pool, gRPC <- composition
Bridge: Runtime -> Pit Core (source) / public Pit (projected)
        Compiler (pure), Env (independent)
        Observer -> Env + Compiler
        composition -> Runtime + Compiler + Env + Observer
```

Follow [Configuration standard](../configuration.md) and [Evolution contracts](../evolution-contracts.md). No project-specific OS configuration variables; canonical owning definitions, explicit arguments, startup options, records and manifests. Use application environment only for genuine host-wide dependency configuration. Environment preparation is explicit. No best-effort owned ProcessGroup provider, scope migration, uncertain replay, second object table, scheduler, ABI Mix project, implicit package installer, or compiler hook. Environment compatibility is host policy, not frozen observation provenance. Standard synchronous Telemetry; structural eligibility only, with local pool reservations. Keep initial serial gRPC/pull profile. Extend capabilities without weakening containment or settlement guarantees.

## Complete coverage index

Confidence values describe recommendation strength. Conditional values distinguish preserving a seam from implementing it immediately.

| ID | Capability | Post-skeleton disposition | Confidence | Document |
|---|---|---|---|---|
| E01 | Shared Python environment contract and component | Build out / migrate within established boundary | 98% | 01 |
| E02 | Local owned execution must have a usable default composition | Build out / migrate within established boundary | 97% | 01 |
| E03 | Setup, status and environment doctor are first-class workflows | Build out / migrate within established boundary | 96% | 01 |
| E04 | An independently deployable Python guest artifact | Build out / migrate within established boundary | 96% | 01 |
| E05 | Compatibility of observed APIs with the selected execution environment | Build out / migrate within established boundary | 97% | 01 |
| W01 | Eligibility-aware scheduling without duplicated capacity ownership | Build out / migrate within established boundary | 98% | 01 |
| W02 | Transport liveness, protocol readiness and execution eligibility are separate facts | Build out / migrate within established boundary | 97% | 01 |
| W03 | Workload requirements and heterogeneous endpoint descriptions | Build out / migrate within established boundary | 94% | 01 |
| W04 | Worker warmup and readiness for stateful workloads | Build out / migrate within established boundary | 94% | 01 |
| W05 | Drain, replacement, recycling and optional worker cohorts | Build out / migrate within established boundary | 96% | 01 |
| W06 | Bounded ingress and workload isolation | Build out / migrate within established boundary | 95% | 01 |
| W07 | An explicit policy for sharing endpoints across selection authorities | Build out / migrate within established boundary | 89% | 01 |
| W08 | Safe failure policy and bounded batch convenience | Build out / migrate within established boundary | 91% | 01 |
| N01 | Operation authorization and deployment trust profiles | Build out / migrate within established boundary | 98% | 01 |
| N02 | Negotiated capabilities must constrain behavior | Build out / migrate within established boundary | 96% | 01 |
| N03 | A documented guest operation/adapter extension seam | Build out / migrate within established boundary | 93% | 01 |
| P01 | Native descriptors and a complete callable/attribute taxonomy | Build out / migrate within established boundary | 99% | 02 |
| P02 | Ordinary awaitables require an explicit semantic policy | Build out / migrate within established boundary | 98% | 02 |
| P03 | Cursor failure semantics and bounded iteration ergonomics | Build out / migrate within established boundary | 98% | 02 |
| P04 | Practical copied-value coverage | Build out / migrate within established boundary | 97% | 02 |
| P05 | Explicit copy/reference/materialization policy | Build out / migrate within established boundary | 94% | 02 |
| P06 | Lexical resource scopes and explicit owner patterns | Build out / migrate within established boundary | 96% | 02 |
| P07 | Python context-manager semantics | Build out / migrate within established boundary | 92% | 02 |
| P08 | Structured foreign exceptions and ergonomic result handling | Build out / migrate within established boundary | 96% | 02 |
| P09 | Explicit Python object protocol operations, not hidden RPCs | Build out / migrate within established boundary | 91% | 02 |
| P10 | Application Python helper modules and packaged helper functions | Build out / migrate within established boundary | 95% | 02 |
| G01 | Per-symbol availability and missing-symbol policy | Build out / migrate within established boundary | 98% | 02 |
| G02 | Multi-source signature and type evidence | Build out / migrate within established boundary | 98% | 02 |
| G03 | Practical public-surface selection and coverage reporting | Build out / migrate within established boundary | 97% | 02 |
| G04 | Idiomatic generated bindings over a faithful base ABI | Build out / migrate within established boundary | 96% | 02 |
| G05 | Documentation, discovery metadata and honest Elixir typespecs | Build out / migrate within established boundary | 96% | 02 |
| G06 | Complete generation identity and namespace ownership | Build out / migrate within established boundary | 96% | 02 |
| G07 | Independent observation and build tooling | Build out / migrate within established boundary | 76% for separable closure; project selected | 02 |
| G08 | Version the generated-binding ABI as a small explicit contract | Build out / migrate within established boundary | 95% for contract; no separate project | 02 |
| O01 | Derived telemetry, diagnostics and a usable status surface | Build out / migrate within established boundary | 97% | 03 |
| O02 | Causal spans, workflow contexts and timeout profiles | Build out / migrate within established boundary | 93% | 03 |
| O03 | Recovery-store authority and operator recovery workflow | Build out / migrate within established boundary | 90% | 03 |
| O04 | Composition and lifecycle helpers for scripts and application tests | Build out / migrate within established boundary | 90% | 03 |
| F01 | Push and bidirectional streaming | Conditional/deferred | 94% to retain the extension requirement; 60% to implement in the first profile | 04 |
| F02 | Host callbacks and bidirectional tools | Conditional/deferred | 95% to defer until the authority model is specified; 58% to implement immediately | 04 |
| F03 | Concurrent, threaded and free-threaded guests | Conditional/deferred | 96% to keep distinct from serial admission; 55% to implement now | 04 |
| F04 | Embedded runtimes and alternate transports | Conditional/deferred | 95% to preserve the existing extension boundary; 45% to implement an embedded profile now | 04 |
| F05 | Large tensors, binary data plane and zero-copy | Conditional/deferred | 95% to reserve explicit data-plane semantics; 62% to implement bulk-copy improvements early; 42% for initial zero-copy | 04 |
| F06 | Durable jobs, multi-BEAM management and resumption | Conditional/deferred | 98% to keep separate from the synchronous FFI contract | 04 |
