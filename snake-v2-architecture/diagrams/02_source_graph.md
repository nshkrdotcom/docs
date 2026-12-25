# 02 — Source graph and package ownership

**Current source.** [Snapshot and status](../current-state.md) · [Foundation D-45](../foundation-freeze.md). Arrows point from consumer to dependency. Names are actual Mix/OTP app identities, not modules or products. Third-party libraries and native toolchain edges are omitted.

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
        GRPC["snakepit_grpc"] --> W
        GRPC --> CORE
        JOBS["snakepit_jobs"] --> CORE
        LINK["snakepit_sub"] --> W
        LINK --> CORE
        IND["snakepit_sub_ind"] --> W
        IND --> CORE
    end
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

The host selects `snakebridge` plus `snakepit_sub` (Linked) or `snakepit_sub_ind` (Independent), or both. Neither provider is implicitly imported by Worker or Bridge. Compiler and Observer stay out of the deployed client. Root Mix projects are development workspaces; consumer fixtures are private. `Snakepit.Direct`, `SnakeBridge.Direct`, `Snakepit.Worker.Guest`, `Snakepit.Worker.Endpoint` and `Snakepit.Managed.Intent` are modules, not additional packages.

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
| `snakepit_grpc` | Optional attached gRPC client and its protobuf projections, not a mandatory carrier for generated guests. |
| `snakepit_jobs` | Optional local persistence implementation and deferred richer durable contracts. |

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

The consumer pins a generation and target manifest; ordinary compilation does not observe or install foreign code. Build and deployment artifacts have independent provenance. A generated package should own its wrapper and depend on Runtime and Core; release publication and detached mixed-consumer qualification remain design gates, not an installed-package claim. No merging source trees, copied shared modules, or implicit dependency substitution.

Next · [Diagram index](README.md)
