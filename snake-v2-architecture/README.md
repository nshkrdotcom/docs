# Snakepit and SnakeBridge

**In development.** The [examples](https://github.com/nshkrdotcom/snakebridge/tree/main/examples) run Markdown plus eight Python and Rust libraries (`orjson`, `gzip`, `io`, `PIL.Image`, `httpx`; `serde_json`, `flate2`, `image`, `regex`) through typed handles, recursive compositional codecs, and Python dynamic-by-default fallback. [Onboarding](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/onboarding.md) explains discovery, selection, generation and preparation.

SnakeBridge generates Elixir calls for reviewed Python and Rust exports. Snakepit admits and executes those calls under one authority. The application chooses the deployment. The generated API stays the same.

## Current scope

The 1 January development build uses sibling Sub, Snakepit and SnakeBridge checkouts. PG3 is the binary encoding. The guest conversation requires protocol 4. Rebuild and seal both guests before use. See [observed checks](qualification.md) for platform coverage.

See [current source baseline and status](current-state.md) for exact source identities, implemented/partial/future distinctions and source landmarks. This is a development architecture, not a released compatibility claim. The root `mix.exs` (`blitz_workspace`) in each repository is authoritative for active Mix projects; its comments identify active qualification-only fixtures. Snakepit gRPC/Protobuf and Jobs are future standalone projects, excluded from active dependencies and routine/shared QC. See [active scope](current-state.md#active-development-scope).

| Profile | Current position |
| --- | --- |
| Linked Direct and Full with `pool: false` | Main generated Python and typed Rust path; one persistent guest per client and one serial lane. |
| Local Independent | Separate opt-in adapter, private intent, renewable custody and reclaim for cleanup. |
| Remote Independent | Agent stdio with controller-side authority. Both controller directions passed the guest protocol 4 recovery check. See [qualification](qualification.md) for limits. |
| Explicit fixed-member Pool | Ready endpoints supplied by the host; concrete source consumer for both languages. Automatic provisioning and wider managed scheduling are not established. |
| Local IPC | Optional native Linux socket or explicit relay on Linux and Windows. |

Moving execution authority to another BEAM node, qualifying broader pooled/attached workloads, expanding language and execution profiles and publishing reproducible packages remain further work. The diagrams separate current source from retained design targets.

## Start here

Before changing the stack, read the [working method](working-method.md) and trace the affected consumer path across its owners.

1. [First build](initial-build.md) follows a call from a reviewed library to a persistent guest. [Direct and Full](20261219/direct.md) explains what to install and what actually starts.
2. [Execution authority](execution-authority.md), [contract ownership](contract-ownership.md) and the [foundation decisions](foundation-freeze.md) define admission, settlement and resource ownership. See [boundaries](boundaries.md) for the native and compiler boundaries.
3. [Full system](full-system.md) describes placement, remote authorities, recovery and scheduling. [Durable jobs](local-jobs.md) is a future standalone extension.
4. [Wire contracts](diagrams/10_wire_and_compatibility.md) specify guest and authority exchanges. [Release gates](20261219/acceptance.md) distinguish design targets from demonstrated support.

The baseline is one pinned local `Worker.Guest` per client with framed stdio and an explicitly selected linked custody adapter. More clients use independent endpoints. `SnakeBridge.start_link/1` requires `pool: false` for this path; `pool: true` provisioning is unsupported. A borrowed executor can implement only `invoke/3`. Package boundaries do not require extra runtime services.

## Vision: the BEAM as an ecosystem of ecosystems

SnakeBridge is a compiler for integrating foreign software ecosystems; Snakepit is the composable execution substrate for those integrations. The BEAM remains the application's orchestration and supervision foundation. The strategic opportunity is to make choosing Elixir independent of having to recreate Rust, Python and other ecosystems in Elixir: reduce the marginal cost of integrating each foreign library while preserving its semantics and selecting honest execution guarantees.

The [ecosystem vision and scaling strategy](vision.md) describes how to evaluate larger library cohorts. Each library needs evidence for the operations it exposes. Some APIs require a reviewed facade. An external call incurs transport costs, while a native function loaded into the VM shares its fault domain.

## System architecture specification

Current generated serial path. Build preparation is separate from runtime; Sub is the selected external custody provider, not a language or scheduling layer.

```mermaid
flowchart TD
    subgraph Build["Explicit offline preparation"]
        Obs["Reviewed Python or Rust evidence"] --> Comp["Pure Bridge compiler"]
        Comp --> Art["Generated Elixir API and approved exports / typed dispatch"]
    end
    Art -. compiled wrapper .-> App["Host application / Task"]
    subgraph Host["One BEAM execution authority"]
        App --> B["Bridge Runtime and Context"]
        B --> G["Snakepit Worker.Guest - one serial gate"]
        B -. optional explicit scheduling .-> P["Fixed-member Pool"]
        P --> G
        G --> A{Selected custody adapter}
        A --> L["snakepit_sub"]
        A --> I["snakepit_sub_ind"]
    end
    L --> S["Sub session and native guardian"]
    I --> N["SubInd local or remote custody"]
    S --> F["Persistent Python or Rust guest"]
    N --> F
    Art -. verified target artifacts .-> F
```

The Pool is optional; it selects an already ready member and does not own its process. The caller may also use an invoke-only executor without these runtime boxes. [System overview](diagrams/01_system_overview.md) preserves the wider design, including attached services and future remote BEAM authority. Arrows describe flows, not source imports or extra processes.

## 1. Component model

The [package graph](diagrams/02_source_graph.md) records all required edges and separate optional extensions. [Binding generation](20261219/generation.md) and the [Rust SDK](native-rust.md) describe build outputs. The [Direct call lifecycle](20261219/direct.md) describes the runtime.

## 2. System design

The [first build](initial-build.md) exercises persistent local Python and typed Rust guests. These documents also describe the contracts for other profiles. Each profile requires its own runtime evidence.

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
| [02 Source graph and package ownership](diagrams/02_source_graph.md) | Component dependencies, public artifacts and asset ownership |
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

- **One physical admission owner.** The selected backend is authoritative; `Worker.Guest` is that owner for the serial generated profile; `Worker.Endpoint` owns the distinct attached/generic worker profile. Pool reservations and structural suitability are not physical admission. Only positively rejected unscoped selection may be retried within its original budget.
- **Separate authority and placement.** Portable targets and resource fences do not contain local process references. The guest may run on another host; one BEAM authority owns initial routing.
- **Independent execution, delivery and cleanup truth.** Unknown execution is never safe replay. Unknown resource publication retires the affected session by default. Loss of a lease or local process is not proof of remote cessation.
- **One resource lifetime authority.** The selected profile owns resources and activities. In the worker profile the foreign guest owns objects; the BEAM Guest or Endpoint owns caller and scope association. Revocation precedes finalization; arbitrary finalizers are not implicitly replayed.
- **Verified custody.** Owned readiness binds authenticated executing peer to exact controlled launch. Linked has no recoverable intent. For Independent workloads, persisted original intent and exclusive authority precede launch; positive reclamation precedes record retirement. Attachment never grants OS kill rights.
- **Faithful and authorized Python semantics.** Ordered dictionary and keyword inputs, explicit omission, exact supported values and scoped references; unsupported domains are rejected. Trusted reflection and constrained named services are distinct.
- **Explicit configuration.** Each setting has one owning definition and immutable resolved instance value. No ambient product-specific OS configuration, hidden interpreter discovery or implicit installation.
- **Deterministic generation.** Observation and compilation are separate. One Plan determines immutable output; semantic ABI, artifact identity, observation provenance and deployment approval are independent.

## 5. Future functional expansion

The linked baseline has a pinned local endpoint per client, bounded values and scoped buffers. Networked guests, managed recovery and scheduling add distinct obligations. Preserve the generated API and prove the additional capabilities separately.

| Future capability | Specification |
| --- | --- |
| Environment preparation, worker/pool policies and services | [Environment, workers and services](future/01-environment-workers-and-services.md) |
| Rich Python semantics, resource conveniences and binding generation | [Python semantics and generation](future/02-python-semantics-and-generation.md) |
| Operational tools, diagnostics and application conveniences | [Operations](future/03-operations.md) |
| Streaming, callbacks, concurrency, embedded runtimes and bulk data | [Additional execution profiles](future/04-conditional-extension-profiles.md) |
| Single-host durable jobs | [Local jobs](local-jobs.md) |
| Multi-BEAM execution, placement, failover and distributed jobs | [Distributed execution](future/05-distributed-execution.md) |

The distributed execution profile extends the effectful Executor/composition boundary. The pure functional core, local Endpoint admission, Pool selection, guest ownership and custody invariants are retained. No live-handle migration, automatic uncertain replay or arbitrary foreign-code cancellation is implied.
