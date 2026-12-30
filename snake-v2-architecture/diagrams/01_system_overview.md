# 01 — System overview

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

## 0. Ecosystem-level view

The [ecosystem vision](../vision.md) puts the BEAM application in control of specialized foreign capabilities. The following map expresses responsibilities and candidate deployment profiles, not runtime dependencies or current qualification.

```mermaid
flowchart TD
    L["Rust, Python and future library ecosystems"] --> C["SnakeBridge observation, review and generation"]
    C --> A["Documented Elixir interfaces and typed adapters"]
    H["OTP application and host policy"] --> A
    A --> P["Snakepit operation and requirements"]
    H -->|trusted evidence and grants| P
    P --> I["Invoke-only local backend"]
    P --> S["One-shot process"]
    P --> W["Persistent worker or pool"]
    P --> R["Independent service"]
    Q["Optional scopes, streams, custody and jobs"] -. selected by profile .-> P
```

## 1. Current source — generated serial execution

```mermaid
flowchart TB
    subgraph Host["One BEAM host"]
        C["Caller / generated wrapper"] --> R["Bridge Runtime and Context"]
        R --> X["Explicit Core.Executor"]
        X -->|pinned| G["Worker.Guest - serial lane"]
        X -. explicit scheduling .-> P["Pool over ready members"]
        P --> G
        X -. borrowed .-> U["Host-supplied backend"]
        G --> A["Selected custody adapter"]
    end
    A -->|Linked| L["Sub session / native guardian"]
    A -->|Independent| I["SubInd via SubInd.Local or SubIndRemote"]
    L --> F["Python or Rust guest"]
    I --> F
    subgraph Tooling["Offline preparation"]
        O["Reviewed observation"] --> Plan["Pure compiler plan"]
        Plan --> Gen["Generated wrapper, exports and typed dispatch"]
    end
    Gen -. compiled source .-> C
    Gen -. verified artifact .-> F
```

The ordinary generated path is stdio. Local IPC is an explicit alternative carrier. No Runtime Registry or Pool is required for a pinned guest; borrowed execution needs no custody. Bridge is a language/semantic boundary, not a runtime process. The host owns selection and supervises its selected clients. See [current status](../current-state.md).

### Ownership summary

| Layer | Owns | Does not own |
| --- | --- | --- |
| Host composition | Local topology, target resolution, store declarations, compatibility choices | Python object state, remote OS authority by default |
| Core | Portable contract, validation, pure attempt transitions; separate bounded Inbox utility | Language semantics or implicit runtime services |
| Pool | Bounded queued work and local reservations, derived structural eligibility | Physical admission, scopes, process reclamation |
| BEAM Guest / attached Endpoint | Current binding and guest incarnation, serial admission, scope routes and caller monitors | Foreign objects, OS cleanup evidence |
| Binding/session | Transport/authentication/session lease and framing | Semantic execution or cleanup truth |
| Custodian | Owned physical containment and recovery obligation | Foreign object semantics |
| Guest | Serial semantic execution, authorization, resources, outcomes | Host topology or scheduling |
| Env/Observer/Compiler | Explicit resolution and acquisition; deterministic binding plan | Runtime process ownership |

## 2. Current source — one BEAM authority, not necessarily one host

```mermaid
flowchart LR
    subgraph Controller["Controller host / BEAM"]
        A["Host application"] --> L["Linked Guest"]
        A --> I["Independent Guest"]
        A --> R["Remote Independent Guest"]
    end
    L --> S["Local Sub session and guardian"]
    S --> G1["Local foreign workload"]
    I --> C["SubInd connection via SubInd.Local"]
    C --> G2["Independent native guardian and workload"]
    R --> D["SubInd connection"]
    D -->|authenticated agent protocol| AG["Native agent on target"]
    AG --> G3["Target guardian and workload"]
```

All three use the same generated call semantics. Only Independent carries a durable original intent and leases. An execution host for Remote Independent needs no BEAM; guest placement is not `Target.node`. The target uses approved profiles, not a caller-supplied arbitrary command. Qualify routes individually.

### Separate attached / managed design profile

```mermaid
flowchart LR
    subgraph Authority["Optional host-supervised Runtime"]
        Reg["Registry / service resolver"] --> E["Attached or owned Endpoint"]
        Reg --> P["Optional Pool"]
        P --> E
        LC["Explicit lifecycle provider"] -. owned only .-> E
    end
    E --> B["Selected Binding"]
    B -->|compatible protocol e.g. attached gRPC| G["External service"]
    LC -. verified containment if owned .-> G
    OP["External operator"] -. attached lifetime .-> G
```

Named local Runtime and the attached client boundary exist separately. A Systemd provider is an alternative design, not the current Sub custody implementation. Attached transport never grants OS ownership. Broader managed, networked and distributed combinations require their own qualification.

## 3. Independent configuration dimensions

| Choice | Alternatives | Independent of |
| --- | --- | --- |
| Target | Direct, pool, custom selector | Guest location and language |
| Ownership | Linked, Independent (local or agent), attached under external ownership; alternative owned providers | Selection policy |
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
