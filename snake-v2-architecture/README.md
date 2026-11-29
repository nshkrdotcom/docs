# Snakepit and SnakeBridge — Architecture

**Architecture specification | Elixir/OTP and foreign execution | November 28, 2026 — post-remediation reconciliation**

Snakepit owns **language-neutral execution**: target resolution, endpoint admission, attempt settlement, resource routing, lifecycle authority and optional scheduling. SnakeBridge owns **Python meaning**: invocation lowering, guest semantics, environment compatibility, observation and reproducible binding generation. Neither a pool nor a compiler is required to make a direct call. Python over authenticated gRPC is the first concrete integration, not a definition of the neutral architecture.

This edition reconciles the supplied `snake-v2-architecture(4).zip`, the subsequent owner-adjudicated architecture, the remediation work packages and both remediated repository working trees. It retains the selected architecture as the normative target; implementation choices and gaps are recorded separately. The delivered source contains substantial corrections, but neither complete skeleton conformance nor runtime qualification is established. Read [implementation status](implementation-status.md), [current interfaces](current-interfaces.md) and [validation](validation.md) for the exact boundary. The complete remediation backlog is included in this bundle, followed by the original feature plan. [Change log](CHANGELOG.md) records edition changes.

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
| [Configuration standard](configuration.md) | Shared configuration conventions, defaults, ownership and precedence |
| [Evolution contracts](evolution-contracts.md) | Recovery, publication, cleanup, custody and compatibility rules |
| [Decisions](decisions.md) | Final contracts, tradeoffs, rejected mechanisms and adjudication history |
| [Requirements](requirements.md) | Requirement traceability and historical falsification criteria |
| [Validation](validation.md) | Current archive evidence, historical checks and unexecuted qualification |
| [Implementation status](implementation-status.md) | C01–C12 and R00–R16 disposition; remaining source work and deferrals |
| [Current interfaces](current-interfaces.md) | Concrete source identities, publication, wire, custody and ABI |
| [Remediation plan](remediation-plan/README.md) | Complete execution backlog, original acceptance matrix and closure rules |
| [Feature implementation plan](implementation-plan/README.md) | Subsequent feature and legacy recovery work |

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

- **Explicit centralized configuration:** the same owning-schema and resolution conventions in both products; immutable per-instance values, one source of defaults, no hidden global lookups or product-specific OS control variables. Use host OTP configuration only for genuine host-wide settings; child-scoped external environment and standard tooling remain separate.
- **Admission:** Endpoint alone decides whether work can execute. Pool reservations and structural eligibility are advisory/accounting state. Reselect only a positively rejected, unscoped invocation within the original budget. Never replay uncertain work or migrate a live scope.
- **Authority:** local Runtime references are symbolic and restart-stable; portable Targets and Scopes contain no local PID or Registry address. Guest objects have one strong-reference authority. A lost session revokes local access but does not prove remote cleanup.
- **Custody:** owned workloads require atomically published versioned intent, exclusive recovery-store authority, peer-to-launch proof before readiness and positive containment evidence before replacement. Compatible upgrades preserve existing custody identities. Attachment grants no OS kill rights. A best-effort process group is not an owned provider. Loss of custody authority never authorizes reclamation.
- **Meaning:** a completed result, a rejected request and unknown execution are distinct from caller delivery and cleanup. Default to replacement after unresolved incarnation uncertainty and session retirement after unresolved publication; verified alternatives fit the same contracts. Initial Python profile is serial, with lossless supported values, explicit scopes, handles and pull cursors; unsupported activity is refused. Failed cleanup is monotonic; arbitrary finalizers are not implicitly replayed. An advanced item that cannot be published invalidates the managed cursor.
- **Security:** trusted reflective Python and constrained named-operation services are distinct profiles; the guest enforces its own surface even when clients bypass the Elixir executor.
- **Generation:** one pure Plan, explicit ABI, immutable output and non-circular generation identity. Deployment policy may approve the same generation across different Python/platform environments; observation provenance alone never proves compatibility.

## Scope and review

Initially one BEAM node hosts local authority resolution. Its workers may be on other machines now. Distributed BEAM authority, callbacks, push/bidirectional streams, concurrent or embedded execution, bulk/zero-copy data planes and durable jobs are separately gated extensions, not hidden promises of the initial contracts. Detailed feature recovery and conditional profile work are retained in `implementation-plan/`; the integrated [skeleton remediation plan](remediation-plan/README.md) comes first. Its updated status ledger distinguishes authored corrections, remaining source obligations and evidence gates.

The ten-component/two-product structure and owner-adjudicated decisions remain intact. Architect for legitimate alternatives; build simple ones now, defer complex ones without fake switches or generic frameworks. [Decisions](decisions.md) and [requirements](requirements.md) retain the normative contracts. `sources.json` and `evidence/current-source-inventory.json` identify the exact current archives, original working trees and changed paths. Earlier source inventories and audit logs are retained as historical evidence, not passing results for the current code. Source citations are repository-relative. The bundle is self-contained for architecture, planning and evidence review; repository guides remain the operational entry points.
