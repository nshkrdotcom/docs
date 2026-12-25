# 12 — Snakepit functional core and effect boundaries

[System architecture](../README.md) · [Architecture contracts](../decisions.md) · [Interfaces](../interfaces.md)

## Current source — serial functional/effect boundaries

```mermaid
flowchart LR
    subgraph Caller["Caller process"]
        B["Bridge Runtime"] --> R["Core Request / Invocation"]
    end
    R --> I["Bounded Inbox and alias offer"]
    I --> G["Worker.Guest effect shell"]
    G -->|event, explicit time and identities| S["Guest.State reducer"]
    S -->|next state and bounded effects| G
    G --> C["Selected custody adapter"]
    C -->|asynchronous receipts| G
    G --> F["Encode / decode PG2 and assess authority"]
    G -->|owner-bound publication / outcome| Caller
    P["Optional Pool / pure Model"] -. reservation on same gate .-> G
```

Core defines the portable contracts and pure decisions. `Snakepit.Inbox` is an intentionally impure utility in the Core package; the installed ETS cell belongs to the effect owner. Frame/GuestMessage codecs live in the Worker package. The actual Direct executor is `Worker.Guest`; `Guest.State` receives explicit time, tokens and events, and the shell owns monitor, timer, Port/adapter interactions and effect scheduling. A borrowed invoke-only executor does not need this shell. No language-specific semantics, Registry, network address or native custody handle belongs in portable Core data.

**Extended functional architecture.** The following sections retain generic Executor/Service/Binding, attached Endpoint, named Runtime, durable jobs and distributed placement contracts. They describe the reusable design, not a required Direct runtime composition.

## 1. Functional core, imperative shell

Snakepit Core is the language-neutral functional contract. It contains portable values and identities, validation, requirement matching, outcome construction and the deterministic Attempt settlement reducer. It declares execution ports; it neither locates services nor starts processes. Worker and Pool own their own state and effectful coordination; pure policy and model decisions in those components consume explicit inputs and do not become additional authorities.

```mermaid
flowchart TD
    subgraph Pure["Functional core and pure local decisions"]
        Data["Target / Request / Operation / Value"]
        Identity["Scope / Handle / Trace"]
        Facts["Eligibility / Requirements"]
        Attempt["Attempt reducer / Outcome"]
        Policy["Pool model and selection policy"]
        Facts --> Policy
        Data --> Attempt
        Identity --> Data
    end
    subgraph Shell["Effectful local shell"]
        App["Host composition / Bridge Context"] --> Exec["Executor"]
        Exec --> Direct["Invoke-only backend"]
        Exec --> Pin["Pinned worker"]
        Pin --> Endpoint
        Exec --> Reg["Full Registry resolver"]
        Reg --> Service["Endpoint or Pool Service"]
        Service --> Endpoint["Endpoint authority"]
        Endpoint --> Bind["Binding"]
        Bind --> Guest["Foreign execution"]
        Endpoint --> Custody["Lifecycle / provider"]
    end
    Data -. explicit inputs .-> Exec
    Policy -. selection decision .-> Service
    Endpoint -->|fenced observations / events| Attempt
    Attempt -->|settlement intent| Endpoint
```

The arrows between pure and effectful layers describe data exchange, not source dependencies. Pool's pure model belongs to Pool, not the Core project. Core's module dependency closure is independent of OTP coordination, gRPC, Python and host topology. Effect owners allocate IDs, measure time, perform I/O, monitor processes and interpret reducer output.

| Core module or contract | Purpose | Effect it does not own |
| --- | --- | --- |
| `Target` | Logical authority, selector and optional placement | Registry, discovery, node connection |
| `Operation`, `Value`, `Contract` | Bounded language-neutral operation/data domain | Python semantics, serialization I/O |
| `Request`, `Trace` | Correlated invocation and remaining duration | Clock, ID allocation, retry orchestration |
| `Attempt`, `Outcome`, `Error` | Deterministic pending/possible-dispatch/settled transitions and result/error data | Physical admission, cancellation, reclamation |
| `Eligibility`, `Requirements`, `Admission` | Advisory suitability matching plus pure dispatch verification of authority, deployment evidence, isolation and host grant | Live capacity, readiness authority, policy storage, global placement |
| `Scope`, `Handle` | Owner and fenced resource identities | Resource table, PID monitor, authorization of the holder |
| `Publication` | Effect-local owner/result/confirmation handoff | Portable or durable receipt, recovery ledger |
| `Executor` | Portable-target execution port | Particular resolver implementation |
| `Service` | Effect-local execution and resource port | Particular Endpoint or Pool implementation |
| `Binding` | Foreign execution transport port | Particular gRPC session or guest protocol implementation |

## 2. Settlement reducer and effect interpretation

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> SettledRejected: not dispatched / pending failure
    Pending --> PossibleDispatch: dispatch intent
    PossibleDispatch --> SettledRejected: positive non-dispatch evidence
    PossibleDispatch --> SettledCompleted: matching completed reply
    PossibleDispatch --> SettledUnknown: loss / invalid reply / deadline
    SettledRejected --> [*]
    SettledCompleted --> [*]
    SettledUnknown --> [*]
```

A matching terminal outcome may itself be rejected or unknown; the diagram highlights the three settlement classes. `Core.Attempt.step/2` returns a state and effect intents. The owning shell correlates the event with the active binding, request and incarnation, performs the effect, and controls admission and resource publication. The reducer does not open or kill a process, free a reservation or confirm delivery. A settled attempt ignores subsequent events; late evidence cannot retroactively alter the caller's returned outcome or resurrect a resource token. Separate authoritative safety state can retain late evidence without re-settling the call.

## 3. Local placement and scope routing

```mermaid
flowchart TD
    T["Target: authority_id / selector / node"] --> V{Validated local placement?}
    V -->|no| R["Rejected unsupported placement"]
    V -->|yes| X["Snakepit.Executor + Runtime.Ref"]
    X --> L["Resolve current local service in Registry"]
    L -->|worker| E["Endpoint"]
    L -->|pool| P["Pool"]
    P -->|unscoped| F["Filter and rank eligible members"]
    F --> E
    P -->|scoped| A["Resolve original endpoint route"]
    A --> E
    E --> C{Atomic final admission + fence checks}
    C -->|admitted| B["Binding dispatch"]
    C -->|positive non-dispatch| N["Rejected"]
    B --> G["Guest"]
```

`Target.node` has the default `:local`; a portable non-local label is valid data but the local `Snakepit.Executor` rejects it with `unsupported_placement`. A guest network address is binding configuration, not an authority-placement label. The optional observation callbacks return local PIDs and subscription references, and `:caller` is trusted effect-local metadata. None is portable. `Scope` identifies authority, authority epoch, domain ID and epoch, scope and owner, with generation and optional pool route metadata. `Handle` adds the scoped object identity. Matching identity is necessary but not sufficient for authorization; local owner association and current session/authority checks remain required.

## 4. Distribution boundary

| Stable contract boundary | Future distributed realization |
| --- | --- |
| Pure request, eligibility, settlement and resource identity | Identical data semantics on each BEAM node |
| `Core.Executor` with portable `Target` | Placement-aware effectful executor and authenticated remote service ingress |
| `Core.Service` with local handles | Service execution at the owning node, not serialized service handles |
| Local Endpoint physical admission and custody | One authoritative endpoint/custodian per incarnation; no duplicate cross-node owners |
| Pool structural matching and local reservations | Optional remote observation/selection adapter; final admission unchanged |
| Effect-local publication confirmation | Remote owner-session-bound delivery protocol; local closure/PID never serialized |
| Local monotonic deadline and portable duration | Remaining duration at each boundary; independent caller timer |

A distributed executor and authority protocol are outside the initial design. They are defined in [Distributed execution](../future/05-distributed-execution.md). Remote Python guests are already represented by the Binding boundary; multi-BEAM control is a separate dimension. The two are composable without moving transport, Python semantics or distributed coordination into Core.

## Durable work

[Decision status](../local-jobs.md) distinguishes durable acceptance from execution and settlement.

Host submission → store commit → fenced runner claim → guest operation → conditional settlement → host lookup. The guest has no database access. See [Jobs](../local-jobs.md).

## Foundation refinement

Core owns OperationRef, exact-request comparison, bounded requirements conjunction and optional resource/transfer/profile shapes. It does not own language IR, scheduling algorithms or bulk transfer. See [foundations](../20261219/foundations.md).
