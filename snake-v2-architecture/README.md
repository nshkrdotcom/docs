# Snakepit and SnakeBridge

## Start here

**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)

**[1 · First build — SnakeBridge Lite and Snakepit Lite](initial-build.md)**

Build order, repository ownership, generated SDKs and the eight required Linux and Windows combinations for Rust and Python with Sub Direct. Includes the consumer workflow and release criteria.

**[2 · Full system — from a local library to distributed execution](full-system.md)**

See where pools, other languages, recovery, streams, large data and multi-BEAM execution fit in the source tree. Follow a call through the system diagrams.

Both guides describe implementation targets. The repositories are architecture skeletons. The [release contract](20261219/acceptance.md) defines the evidence needed before claiming support.

**[3 · Decisions before implementation](boundaries.md)** · [Native Rust architecture](native-rust.md)

Follow D-27 through D-34 for ownership, dependency direction, execution and compiler identities. The native guide covers crate design, memory, concurrency and FFI.

## Architecture decisions

Snakepit executes operations. SnakeBridge generates documented Python and Rust calls and lowers them into those operations. The only required executor callback is `invoke/3`. Worker supervision, resource scopes, scheduling and durable jobs are optional profiles.

The [19 December amendment](20261219/README.md) governs [execution](20261219/execution.md), [binding generation](20261219/generation.md) and [Lite and Full source compositions](20261219/lite.md). Read the [architecture review](20261219/architecture-review.md) for limitations and design rationale.

## Vision: the BEAM as an ecosystem of ecosystems

SnakeBridge is a compiler for integrating foreign software ecosystems; Snakepit is the composable execution substrate for those integrations. The BEAM remains the application's orchestration and supervision foundation. The strategic opportunity is to make choosing Elixir independent of having to recreate Rust, Python and other ecosystems in Elixir: reduce the marginal cost of integrating each foreign library while preserving its semantics and selecting honest execution guarantees.

Read the [ecosystem vision and scaling strategy](vision.md) for Rust-first library cohorts, the integration factory, distribution and measurable adoption criteria. This is an ambition supported by the RFC 002 design, not a claim that the skeleton is qualified or that foreign execution has no physical trade-offs. A NIF still shares the VM fault domain, an external call still pays its transport cost, and some libraries need reviewed facades.

## Full only · durable-job storage decision under review

**Required behavior.** An acknowledged job remains discoverable after a BEAM restart. A surviving worker can finish it and publish its result while the host is down. If the worker dies after a possible side effect and before recording the outcome, recovery reports `unknown` and never silently replays the job.

**Proposed mechanism.** The skeleton demonstrates one trusted Linux worker and its BEAM clients sharing a SQLite database on a local filesystem. The storage model remains open for the Full jobs profile. SQLite, direct guest writes, and a shared filesystem are choices to review together. The recovery guarantees above are the criteria for evaluating alternatives.

## System architecture specification

[Snakepit](https://github.com/nshkrdotcom/snakepit/tree/rfc/002-v2-architecture) is the language-neutral execution and lifecycle substrate for foreign workloads. [SnakeBridge](https://github.com/nshkrdotcom/snakebridge/tree/rfc/002-v2-architecture) defines Python and Rust interoperability, environments, guest semantics and reproducible binding generation on that substrate. The host application owns its topology and supervision. A direct worker invocation requires neither a pool nor a compiler.

The design spans local Rust and Python guests, independently operated remote services, explicitly owned workers, direct invocation, optional scheduling and scoped foreign objects. The persistent Python reference profile uses authenticated unary gRPC, exclusive leased sessions, serial semantic execution and pull cursors. Additional languages, transports and execution profiles use the neutral interfaces subject to their own negotiated guarantees.

```mermaid
flowchart TD
    App[Host application] --> RT[SnakeBridge Runtime]
    RT --> X[Core Executor]
    X -->|borrowed| L[Local or remote operation backend]
    X -->|per attempt| C[One-shot command]
    X -->|persistent| EP[Worker Endpoint]
    X -->|pooled| P[Pool]
    P --> EP
    EP --> B[Binding]
    B <-->|gRPC or framed stdio| G[Python Guest]
    B <-->|socket or framed stdio| R[Rust Guest]
    Cust[Lifecycle or external operator] -. containment .-> G
    Cust -. containment .-> R
    Env[Environment resolution] --> Obs[Observer]
    Obs --> Comp[Pure semantic IR and reviewed plan]
    Comp --> Gen[Immutable generated bindings and native dispatch]
    Gen --> App
    Env -. host approval .-> RT
```

Functional arrows describe invocation, deployment and build flows, not source dependencies. The source graph and publication graph are specified separately.

## 1. Component model

| Repository | Component | Responsibility |
| --- | --- | --- |
| Snakepit | `core/snakepit_core` | Portable data, execution ports, request/outcome contracts, eligibility and requirements |
| Snakepit | core/snakepit_lite | Direct executors and optional endpoint connections |
| Snakepit | core/snakepit_worker | Endpoint admission, settlement, scope routes and drain |
| Snakepit | core/snakepit_managed | Recoverable lifecycle and custody |
| Snakepit | extensions/snakepit_sub | Optional volatile custody and one-shot commands |
| SnakeBridge | apps/snakebridge_lite | Explicit contexts and optional endpoint connections |
| SnakeBridge | core/snakebridge_channel | Python channel assets |
| SnakeBridge | `native/rust/crates` | Rust observer and guest SDK |
| Snakepit | `core/snakepit_pool` | Logical reservations, bounded waiting, selection and derived eligibility |
| Snakepit | `extensions/snakepit_grpc` | Authenticated transport, protocol framing, leased sessions and fenced loss events |
| Snakepit | `core/snakepit` | Host composition, symbolic resolution, supervision, management and Telemetry |
| SnakeBridge | `core/snakebridge_runtime` | Context, semantic ABI, invocation lowering, Python guest and resources |
| SnakeBridge | `core/snakebridge_compiler` | Pure observation normalization, binding Plan, source emission and export comparison |
| SnakeBridge | `tools/snakebridge_env` | Environment declarations, interpreter resolution, preparation and compatibility policy |
| SnakeBridge | `tools/snakebridge_observer` | Effectful acquisition, Build, generation tasks and immutable artifact publication |
| SnakeBridge | `apps/snakebridge` | Public product composition, guest launch and Full wiring |

Lite is the starter source composition. The current Full flat Weld projections are isolated research fixtures, not release candidates. Lite and Full must coexist with canonical shared module, OTP app and private asset ownership before publication; exact package partitioning remains open. See [the release boundary](20261219/lite.md). The independently deployable Python guest is a separate artifact.

## 2. Skeleton design

The skeleton defines the complete structural and behavioral foundation of both products: component dependencies, public boundaries, process topology, request and resource authority, transport and lifecycle, Python ABI, environment resolution, and generation. These contracts specify the design, not a certification of runtime behavior. The following documents define the skeleton; future functional expansion is specified separately in section 5.

| Document | Scope |
| --- | --- |
| [Ecosystem vision and scaling strategy](vision.md) | Product thesis, Rust-first cohorts, contribution workflow, evidence and marginal integration cost |
| [Foundational refinement](20261219/foundations.md) | D-17–D-26: authoritative plan, operation-bound admission, resource domains, distribution and lifecycle seams |
| [Architecture contracts](decisions.md) | D-01–D-26: decomposition, configuration, authority, execution, trust, generation and integration scale |
| [System requirements](requirements.md) | Capability requirements and C01–C12 safety invariants |
| [Interfaces and contract identities](interfaces.md) | Neutral request, publication, wire, custody, Python ABI and generation identities |
| [Configuration standard](configuration.md) | Owning definitions, validation, precedence, immutable per-instance values, defaults and secrets |
| [Lifetime, recovery and compatibility](evolution-contracts.md) | Recovery, publication, finalization, durable records and release compatibility |
| [Conformance and qualification](qualification.md) | Acceptance matrix, real deployment checks and differential Python interoperability |

## 3. Diagram atlas

| Diagram chapter | Design coverage |
| --- | --- |
| [01 System overview](diagrams/01_system_overview.md) | Functional layers, deployment and independent configuration dimensions |
| [02 Source graph and Weld](diagrams/02_source_graph_and_weld.md) | Component dependencies, public artifacts and asset ownership |
| [03 Execution paths](diagrams/03_execution_paths.md) | Direct, pool and scoped selection; final admission and readiness |
| [04 Runtime ownership and supervision](diagrams/04_runtime_ownership_and_supervision.md) | OTP topology, symbolic references and single state owners |
| [05 Distribution and failure boundaries](diagrams/05_distribution_and_failure_boundaries.md) | Identity, outcomes, transport loss, failure domains and distributed placement |
| [06 Configuration, environments and generation](diagrams/06_configuration_environment_and_generation.md) | Explicit resolution, evidence, host approval, pure compiler and guest packaging |
| [07 Guest semantics and trust](diagrams/07_guest_semantics_and_trust.md) | Semantic transaction, authorization, Python values, activities and cursor lifetime |
| [08 Publication and incarnation recovery](diagrams/08_publication_and_recovery.md) | Original-owner confirmation, settlement and delivery, lease loss, cleanup and safe handoff |
| [09 Owned custody](diagrams/09_owned_custody.md) | Launch-to-peer proof, persistent intent, recovery and retirement |
| [10 Wire protocol and compatibility](diagrams/10_wire_and_compatibility.md) | Frame and body contract, tagged values, capability negotiation, independent release contracts |
| [11 Configuration and deployment lifecycle](diagrams/11_configuration_and_deployment.md) | Resolved inputs, environment approval lifetime, rolling member update and release qualification |
| [12 Snakepit functional core](diagrams/12_functional_core.md) | Neutral data, pure reducers, effects, routing and the distributed extension boundary |

## 4. Fundamental guarantees

- **One physical admission owner.** The selected backend is authoritative; Endpoint is that owner for the worker profile. Pool reservations and structural suitability are not physical admission. Only positively rejected unscoped selection may be retried within its original budget.
- **Separate authority and placement.** Portable targets and resource fences do not contain local process references. The guest may run on another host; one BEAM authority owns initial routing.
- **Independent execution, delivery and cleanup truth.** Unknown execution is never safe replay. Unknown resource publication retires the affected session by default. Loss of a lease or local process is not proof of remote cessation.
- **One resource lifetime authority.** The selected profile owns resources and activities. In the worker profile Guest owns objects, and Endpoint owns caller and scope association. Revocation precedes finalization; arbitrary finalizers are not implicitly replayed.
- **Verified custody.** Owned readiness binds authenticated executing peer to exact controlled launch. Atomic durable intent and exclusive authority precede launch; positive reclamation precedes record retirement. Attachment never grants OS kill rights.
- **Faithful and authorized Python semantics.** Ordered dictionary and keyword inputs, explicit omission, exact supported values and scoped references; unsupported domains are rejected. Trusted reflection and constrained named services are distinct.
- **Explicit configuration.** Each setting has one owning definition and immutable resolved instance value. No ambient product-specific OS configuration, hidden interpreter discovery or implicit installation.
- **Deterministic generation.** Observation and compilation are separate. One Plan determines immutable output; semantic ABI, artifact identity, observation provenance and deployment approval are independent.

## 5. Future functional expansion

The skeleton execution profile is one local BEAM routing authority with local or networked guests, serial managed execution, bounded values, scoped references and pull cursors. Future capabilities extend its functional surface. Each uses the existing component boundaries, and profiles with different execution guarantees declare those guarantees separately.

| Future capability | Specification |
| --- | --- |
| Environment preparation, worker/pool policies and services | [Environment, workers and services](future/01-environment-workers-and-services.md) |
| Rich Python semantics, resource conveniences and binding generation | [Python semantics and generation](future/02-python-semantics-and-generation.md) |
| Operational tools, diagnostics and application conveniences | [Operations](future/03-operations.md) |
| Streaming, callbacks, concurrency, embedded runtimes and bulk data | [Additional execution profiles](future/04-conditional-extension-profiles.md) |
| Single-host durable jobs | [Local jobs](local-jobs.md) |
| Multi-BEAM execution, placement, failover and distributed jobs | [Distributed execution](future/05-distributed-execution.md) |

The distributed execution profile extends the effectful Executor/composition boundary. The pure functional core, local Endpoint admission, Pool selection, guest ownership and custody invariants are retained. No live-handle migration, automatic uncertain replay or arbitrary foreign-code cancellation is implied.
