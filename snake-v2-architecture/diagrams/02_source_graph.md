# 02 — Source graph and package ownership

**Current source.** [Published baseline and status](../current-state.md) · [Foundation D-45](../foundation-freeze.md). Arrows point from consumer to dependency. Names are actual Mix/OTP app identities, not modules or products. Third-party libraries and native toolchain edges are omitted.

```mermaid
flowchart TD
    subgraph Bridge["SnakeBridge"]
        SB["snakebridge"] --> BRT["snakebridge_runtime"]
        OBS["snakebridge_observer"] --> ENV["snakebridge_env"]
        OBS --> CMP["snakebridge_compiler"]
    end
    subgraph Pit["Snakepit"]
        W["snakepit"] --> CORE["snakepit_core"]
        RT["snakepit_runtime"] --> W
        RT --> CORE
        RT -. optional .-> POOL["snakepit_pool"]
        POOL --> CORE
        LINK["snakepit_sub"] --> W
        LINK --> CORE
        IND["snakepit_sub_ind"] --> W
        IND --> CORE
    end
    subgraph Future["Future standalone Pit projects — outside active QC"]
        GRPC["snakepit_grpc"]
        JOBS["snakepit_jobs"]
    end
    GRPC --> W
    GRPC --> CORE
    JOBS --> CORE
    SB --> W
    SB --> CORE
    BRT --> CORE
    subgraph Sub["External custody library"]
        SUB["sub"] --> SC["sub_core"]
        SI["sub_ind"] --> SC
    end
    LINK --> SUB
    LINK --> SC
    IND --> SI
    IND --> SC
```

The host selects `snakebridge` plus `snakepit_sub` (Linked) or `snakepit_sub_ind` (Independent), or both. Neither provider is implicitly imported by Worker or Bridge. Compiler and Observer stay out of the deployed client. Root Mix projects are development workspaces; their explicit `blitz_workspace` lists, not this package graph, are authoritative for routine QC. See the [active scope](../current-state.md#active-development-scope) for private consumer fixtures and preparation-dependent qualification. Future extensions depend on active contracts, never the reverse. `Snakepit.Direct`, `SnakeBridge.Direct`, `Snakepit.Worker.Guest`, `Snakepit.Worker.Endpoint` and `Snakepit.Managed.Intent` are modules, not additional packages.

## Example dependencies

Bridge `examples/mix.exs` gives one private application several compositions. Dashed edges show build outputs. The host selects one provider or explicitly combines both.

```mermaid
flowchart TD
    Prep["Author prepares the selected release"] -.-> API["Generated Elixir modules"]
    Prep -.-> Assets["Pinned guest and exports"]
    Client["Client only"] --> API
    Host["Host launching a guest"] --> API
    API --> Runtime["snakebridge_runtime"]
    Runtime --> Core["snakepit_core"]
    API --> Core
    Host --> Bridge["snakebridge"]
    Bridge --> Assets
    Host --> Choice{"Explicit custody"}
    Choice --> Linked["snakepit_sub"]
    Choice --> Independent["snakepit_sub_ind"]
    Linked --> Sub["sub"]
    Independent --> Ind["sub_ind"]
```

The upper graph lists all library edges, including shared Core dependencies omitted here. The compiler and observer run during preparation. Run `mix deps.tree --only client` to check that the generated client takes neither provider.

## Choose a dependency

| Consumer | Package | What it owns |
| --- | --- | --- |
| Generated client with borrowed executor | `snakebridge_runtime` | Context and semantic invocation; depends on `snakepit_core`. |
| Pinned external Python or Rust | `snakebridge` + selected custody adapter | Manifest verification, launch and ready context over `Snakepit.Direct`. |
| Explicit fixed-member scheduling | `snakepit_pool` + selected ready endpoints | Bounded coordinator; members keep execution and lifecycle authority. |
| Named local service composition | `snakepit_runtime` + selected worker/provider/binding | Host-owned Runtime/Registry, resolution and managed lifecycle seams. Pool dependency is optional. |
| Reproducible build from evidence | `snakebridge_compiler` | Pure transformation to reviewed plan and outputs. |
| Environment preparation | `snakebridge_env` | Explicit interpreter resolution and evidence. |
| Live inspection and generation | `snakebridge_observer` | Effectful acquisition, Cargo queries, compiler invocation and immutable publication. |

## Snakepit composition

| Package | Responsibility |
| --- | --- |
| `snakepit_core` | Portable data, pure decisions, execution ports and explicitly effectful bounded Inbox utility. |
| `snakepit` | Direct API, serial Guest, attached Endpoint, framing and custody/transport ports. |
| `snakepit_sub` | VM-bound adapter using Sub; no durable intent store. |
| `snakepit_sub_ind` | Independent adapter using SubInd; private intent and original-domain reclamation. |
| `snakepit_pool` | Optional scheduling over Core targets or fixed ready member descriptors. |
| `snakepit_runtime` | Optional registered resolution, supervision and lifecycle inventory. |

## Future standalone Snakepit projects

| Package | Responsibility (not active integration) |
| --- | --- |
| `snakepit_grpc` | Attached gRPC client and Protobuf projections; compatible server not shipped. |
| `snakepit_jobs` | Local copied-value persistence implementation and deferred richer durable contracts. |

Each has its own Mix project and tests. Neither participates in active dependencies, shared consumer tests or ordinary Blitz QC.

## Native and build artifact ownership

```mermaid
flowchart LR
    PS["Pit Python SDK"] --> PY["Approved Python environment and guest"]
    BS["Bridge Python handlers"] --> PY
    RS["Pit Rust SDK"] --> R["Consumer Rust executable"]
    BG["Bridge Rust guest SDK"] --> R
    CR["Selected Rust crate and typed generated dispatch"] --> R
    OBS["Bridge observation and compiler tools"] -. emits reviewed outputs .-> CR
    OBS -. emits wrapper and export table .-> B["Elixir consumer build"]
    SUB["Selected Sub native guardian"] -. owns native workload .-> R
    SUB -. owns native workload .-> PY
```

The consumer pins a generation and target manifest; ordinary compilation does not observe or install foreign code. Build and deployment artifacts have independent provenance. A generated package should own its wrapper and depend on Runtime and Core; the five detached local consumer modes have passed on both hosts (see [development evidence](../current-state.md#qualified-development-evidence)). Public package-registry release and publication are outside current development qualification. No merging source trees, copied shared modules, or implicit dependency substitution.

Next · [Diagram index](README.md)
