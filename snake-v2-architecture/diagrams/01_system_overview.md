# 01 — System overview

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

## 0. Ecosystem-level view

The [ecosystem vision](../vision.md) puts the BEAM application in control of specialized foreign capabilities. The following map expresses responsibilities and candidate deployment profiles, not runtime dependencies or current qualification.

```mermaid
flowchart TD
    L[Rust, Python and future library ecosystems] --> C[SnakeBridge observation, review and generation]
    C --> A[Documented Elixir interfaces and typed adapters]
    H[OTP application and host policy] --> A
    A --> P[Snakepit operation and requirements]
    H -->|trusted evidence and grants| P
    P --> I[Invoke-only local backend]
    P --> S[One-shot process]
    P --> W[Persistent worker or pool]
    P --> R[Independent service]
    Q[Optional scopes, streams, custody and jobs] -. selected by profile .-> P
```

The following detailed diagram describes the persistent Python reference profile among these choices.

## 1. One system, independent execution and language semantics

```mermaid
flowchart TB
    subgraph Host[One BEAM host application]
        C[Caller / generated binding] --> R[SnakeBridge Runtime]
        R --> X[Core Executor]
        X -->|borrowed executor| D[Operation backend]
        X -->|one shot| Cmd[Per-attempt custody]
        X -->|direct worker| E1[Endpoint A]
        X -->|pool target| P[Optional Pool]
        P --> E1
        P --> E2[Endpoint B]
        E1 --> B1[Binding A]
        E2 --> B2[Binding B]
        Config[Explicit host configuration] --> X
        Config --> E1
        Config --> P
        Telemetry[Standard Telemetry integration]
        E1 -. observations .-> Telemetry
        P -. observations .-> Telemetry
    end
    B1 <-->|gRPC| G1[Python Guest: local attached or owned]
    B2 <-->|authenticated gRPC / TLS| G2[Python Guest: remote attached]
    O[Custodian, if owned] -. containment and reclamation .-> G1
    EX[External operator] -. lifecycle .-> G2
    subgraph Tooling[Explicit build / environment tooling]
        ENV[Env resolution and evidence] --> OBS[Observer acquisition]
        OBS --> IR[Recorded observation data]
        IR --> Plan[Coverage and selected operations]
        Plan --> COMP[Pure Compiler]
        COMP --> GEN[Immutable generated sources and manifest]
    end
    GEN -. ordinary compiled source .-> C
    ENV -. explicit host compatibility policy .-> Config
```

This is a functional map. It does not imply every box is a process, Mix project or deployable service. Python meaning never moves into Pit. A generated function has no knowledge of endpoint PIDs, gRPC channels or a pool's queue. Environment preparation and observation are explicit development/deployment activities, not part of every invocation.

### Ownership summary

| Layer | Owns | Does not own |
| --- | --- | --- |
| Host composition | Local topology, target resolution, store declarations, compatibility choices | Python object state, remote OS authority by default |
| Core | Portable contract, validation, attempt transitions | Mutable state or transport effects |
| Pool | Bounded queued work and local reservations, derived structural eligibility | Physical admission, scopes, process reclamation |
| Endpoint | Current binding and guest incarnation, serial admission, scope routes and caller monitors | Python objects, OS evidence |
| Binding/session | Transport/authentication/session lease and framing | Semantic execution or cleanup truth |
| Custodian | Owned physical containment and recovery obligation | Foreign object semantics |
| Guest | Serial semantic execution, authorization, resources, outcomes | Host topology or scheduling |
| Env/Observer/Compiler | Explicit resolution and acquisition; deterministic binding plan | Runtime process ownership |

## 2. Initial deployment is one BEAM authority, not one host

```mermaid
flowchart LR
    subgraph A[BEAM host A]
        App[Host / Runtime]
        App --> EP1[Direct endpoint]
        App --> P[Pool]
        P --> EP2[Endpoint]
        P --> EP3[Endpoint]
        Cust[Owned custodian] -.-> EP2
    end
    subgraph Local[Same machine]
        L1[Externally launched Python]
        L2[Systemd-contained Python]
    end
    subgraph Remote[Another host or container]
        L3[Independently operated Python]
    end
    EP1 <-->|loopback or TLS| L1
    EP2 <-->|gRPC| L2
    Cust -. verified custody .-> L2
    EP3 <-->|TLS| L3
```

Direct, pooled and custom targets use the same authority contract. An attached local process has the same ownership boundary as an attached remote process. A remote worker's network endpoint is binding configuration; it is not the `Target.node` field. An owned provider is selected explicitly and must prove its containment guarantees. Do not infer custody from locality, use a bare Port as a containment proof, or automatically fall back to a weaker provider on another OS.

## 3. Independent configuration dimensions

| Choice | Alternatives | Independent of |
| --- | --- | --- |
| Target | Direct, pool, custom selector | Guest location and language |
| Ownership | Attached, verified owned | Selection policy |
| Semantic profile | Trusted reflective Python, constrained named operations | Physical placement and transport |
| Build/deploy path | Bundled or independently installed guest; explicit offline generation | Per-call admission |

A configured workload may require warmup before it is eligible. Negotiated capabilities and explicit host compatibility constraints participate in selection and final admission. They are not authorization credentials on the wire. The guest validates its own profile even for a client that never uses the default BEAM resolver.

## 4. Deliberate extension boundary

```text
Initial profile: local Executor -> local Service -> Binding -> local or remote Guest
Distributed profile: placement-aware Executor -> authenticated owner service -> same contract
```

Future BEAM authority placement, alternate bindings, asynchronous/concurrent execution profiles, callbacks, streams or new data planes require explicit negotiated semantics and their own evidence. The neutral identity and outcome contract remains stable; no hidden distributed registry, generic task resurrection or speculative extra Mix project is introduced.

See [Snakepit functional core](12_functional_core.md) and [distributed execution](../future/05-distributed-execution.md) for the exact neutral/effect boundary and the multi-BEAM profile.

Next: [Source graph and package ownership](02_source_graph.md).

## Foundation refinement

Build-side semantic IR and reviewed plan are the single source of generated contracts; invocation uses Invocation.ref, host constraints and principal-bound backend admission. See [foundations](../20261219/foundations.md).
