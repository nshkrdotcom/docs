# Snakepit and SnakeBridge — Architecture

**Architecture specification | Elixir/OTP and foreign execution | November 28, 2026**

Snakepit owns **language-neutral execution**: target resolution, endpoint admission, attempt settlement, resource routing, lifecycle authority and optional scheduling. SnakeBridge owns **Python meaning**: invocation lowering, guest semantics, environment compatibility, observation and reproducible binding generation. Neither a pool nor a compiler is required to make a direct call. Python over authenticated gRPC is the first concrete integration, not a definition of the neutral architecture.

This specification describes the selected pre-implementation architecture and the revised source skeletons, not a finished product. A selected contract is normative even where a skeleton exposes only a minimal implementation. [Validation](validation.md) distinguishes observed behavior, static source evidence and unexecuted gates. The implementation-phase docset is maintained separately and may be placed alongside this bundle; it is not required to understand these contracts.

## Architecture at a glance

```mermaid
flowchart LR
    Host[Host application] --> API[SnakeBridge Runtime]
    API --> Exec[Core Executor port]
    Exec --> Direct[Worker Endpoint]
    Exec --> Pool[Optional Pool]
    Pool --> Direct
    Direct --> Binding[Core Binding port / gRPC]
    Binding --> Guest[Python Guest / registered adapters]
    Owner[Owned custodian or external operator] -. lifecycle .-> Guest
    Env[Env resolution and host compatibility] --> Host
    Env --> Observe[Observer]
    Observe --> Compiler[Pure Compiler]
    Compiler --> Generated[Immutable generated bindings]
    Generated --> API
```

The solid arrows are a functional flow, not a Mix dependency graph. Runtime never imports Pool or gRPC; Observer never imports Runtime or Snakepit. Environment compatibility is chosen by host policy, not by the machine that happened to generate bindings.

## Read the architecture

| Document | Focus |
| --- | --- |
| [01 System overview](diagrams/01_system_overview.md) | Execution, tooling, local and remote deployment |
| [02 Source graph and Weld](diagrams/02_source_graph_and_weld.md) | Ten component projects, fourteen Mix files, two public Hex artifacts |
| [03 Execution paths](diagrams/03_execution_paths.md) | Direct, pooled, scoped and remote paths; readiness and safe reselection |
| [04 Runtime ownership and supervision](diagrams/04_runtime_ownership_and_supervision.md) | OTP topology, restart-stable references, custody, drain and resource truth |
| [05 Distribution and failure boundaries](diagrams/05_distribution_and_failure_boundaries.md) | Portable identity, wire session fences, uncertainty and future placement |
| [06 Configuration, environments and generation](diagrams/06_configuration_environment_and_generation.md) | Explicit inputs, compatibility approvals, guest packaging and generation identity |
| [07 Guest semantics and trust](diagrams/07_guest_semantics_and_trust.md) | One execution transaction, adapters, result policy, cursor and activity lifetime |
| [Decisions](decisions.md) | Final contracts, tradeoffs, rejected mechanisms and adjudication history |
| [Requirements](requirements.md) | Requirement traceability and historical falsification criteria |
| [Validation](validation.md) | Reproducible checks and the exact status of the delivered skeletons |

## Composition

| Repository | Source component | Responsibility |
| --- | --- | --- |
| Snakepit | `core/snakepit_core` | Pure portable types, attempt model, eligibility and requirements, effect ports |
| | `core/snakepit_worker` | Physical admission, scopes, readiness, custody interface and owned lifecycle |
| | `core/snakepit_pool` | Bounded logical reservations, selection and queueing; derived eligibility |
| | `extensions/snakepit_grpc` | Authenticated transport, leased sessions, framing and fenced loss events |
| | `core/snakepit` | Host topology, explicit runtime resolution, management, standard Telemetry |
| SnakeBridge | `core/snakebridge_runtime` | Context, semantic invocation ABI, Python guest and resource semantics |
| | `core/snakebridge_compiler` | Pure recorded-data normalization, Plan, emission and export comparison |
| | `tools/snakebridge_env` | Environment declaration, interpreter resolution, preparation plans, compatibility |
| | `tools/snakebridge_observer` | Effectful acquisition, `SnakeBridge.Build`, publication of generated bindings |
| | `apps/snakebridge` | Guest launch, public API and product composition |

Each repository has a tooling-only root. Bridge also has two integration fixtures. Internal projects are not separate public packages. Real Weld projection is intended to produce one `:snakepit` and one `:snakebridge` OTP application, with Bridge depending on the public Pit product. The independently installable Python guest is a third distribution artifact, not a third Hex package or Mix project.

## Non-negotiable boundaries

- **Explicit configuration:** zero required project-specific OS environment variables. Configure functions by arguments and processes by startup options; use host OTP configuration only for genuine host-wide settings. Standard tooling variables and essential, child-scoped external process overrides are exceptions, not an alternative configuration plane.
- **Admission:** Endpoint alone decides whether work can execute. Pool reservations and structural eligibility are advisory/accounting state. Reselect only a positively rejected, unscoped invocation within the original budget. Never replay uncertain work or migrate a live scope.
- **Authority:** local Runtime references are symbolic and restart-stable; portable Targets and Scopes contain no local PID or Registry address. Guest objects have one strong-reference authority. A lost session revokes local access but does not prove remote cleanup.
- **Custody:** owned workloads require durable intent, exclusive recovery-store authority and positive containment evidence before replacement. Attachment grants no OS kill rights. A best-effort process group is not an owned provider. Loss of custody authority never authorizes reclamation.
- **Meaning:** a completed result, a rejected request and unknown execution are distinct. Initial Python profile is serial, with explicit scopes, copied values, handles and pull cursors. Ordinary awaitables are refused explicitly. An advanced item that cannot be published invalidates the cursor.
- **Security:** trusted reflective Python and constrained named-operation services are distinct profiles; the guest enforces its own surface even when clients bypass the Elixir executor.
- **Generation:** one pure Plan, explicit ABI, immutable output and non-circular generation identity. Deployment policy may approve the same generation across different Python/platform environments; observation provenance alone never proves compatibility.

## Scope and review

Initially one BEAM node hosts local authority resolution. Its workers may be on other machines now. Distributed BEAM authority, callbacks, push/bidirectional streams, concurrent or embedded execution, bulk/zero-copy data planes and durable jobs are separately gated extensions, not hidden promises of the initial contracts. Detailed feature recovery, implementation sequencing and conditional profile work belong in the separate implementation-phase docset.

The revised architecture resolves the later independent review and the six subsequent critiques, including the executive configuration override. See the [decision record](decisions.md) for the precise resolutions, and [requirements](requirements.md) for the preserved legacy and design requirements. `sources.json` and `evidence/source_inventory.json` preserve provenance and exact snapshot hashes. Source citations use repository-relative paths; the repository guides remain the authoritative operational instructions. The architecture bundle can be reviewed without fetching earlier design documents.
