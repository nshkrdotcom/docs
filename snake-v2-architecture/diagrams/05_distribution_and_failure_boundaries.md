# 05 — Distribution and failure boundaries

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

## 1. Portable authority is separate from connection placement

```mermaid
flowchart LR
    T[Target: authority, selector, node] --> X[Executor with local Runtime.Ref]
    X --> E[Endpoint: authority epoch, worker, incarnation]
    E --> B[Binding: local reference + session identity]
    B --> G[Guest at configured network endpoint]
```

`Target.node` is optional BEAM authority placement; initial composition accepts local placement only. A remote guest already works through an authenticated binding to the local authority. `Runtime.Ref`, subscriber refs, local PIDs, monotonic readings and credential paths are effect-local and not part of the portable request. Request and attempt IDs are bounded strings and trace spans propagate causality, not authorization.

| Identity | Meaning |
| --- | --- |
| Authority ID / epoch | Logical owner and current scope-routing generation |
| Worker ID / incarnation | Logical endpoint and actual foreign execution incarnation |
| Binding reference / session ID | Current local binding event source and leased wire session |
| Request / semantic attempt / selection | Logical operation, semantic submission and distinct routing observations; no implicit deduplication |
| Scope / handle / owner / publication | Resource identity, original owner association and pre-dispatch publication correlation; not a replay key |
| Trace / span | Diagnostic causal relationship; not retry key |
| Eligibility token / sequence | Local observation source and order within current epoch |
| Generation ID / ABI | Compiler artifact identity and structural runtime compatibility |

## 2. Three outcomes, separate future eligibility

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Rejected: positive non-dispatch evidence
    Pending --> Submitted: possible dispatch
    Submitted --> Completed: validated terminal result
    Submitted --> Unknown: lost result or uncertain execution
    Submitted --> Rejected: positive non-dispatch result from binding / guest
    Completed --> [*]
    Rejected --> [*]
    Unknown --> [*]
```

A completed outcome can contain a semantic error. A rejected outcome establishes the operation was not dispatched/effected according to its contract. An unknown outcome establishes neither success nor cessation. Only a valid matching terminal result is accepted. No automatic replay of unknown work. Pool reselection after recognized pre-dispatch rejections retains the original deadline/correlation, is unscoped only, and excludes tried candidates. It is not a new executed attempt.

## 3. Binding loss while an invocation is in flight

```mermaid
sequenceDiagram
    participant E as Endpoint
    participant S as gRPC Session
    participant G as Guest lease + execution
    E->>S: current binding / session
    S->>G: execute request
    Note over G: execution may continue
    S-->>E: fenced session_lost event
    E->>E: withdraw future eligibility
    alt validated terminal result arrives
        E->>E: preserve completed result; resources may be revoked
    else no terminal evidence
        E->>E: settle unknown; quarantine incarnation
    end
    Note over E,G: session loss does not prove cleanup or cessation
```

The envelope contains `Frame.protocol` and `session_id`; the local event uses these identities without altering the wire envelope. Binding hello exposes current session/fence facts. Endpoint verifies current reference, worker, incarnation and session, and monitors source death. Valid peer `session_lost` rejections also initiate loss handling. The lease may still be active, cleanup may be pending, or cleanup may fail. A guest must not admit replacement authority merely because a socket closed. If loss occurs idle, local access is revoked and future work unavailable; if uncertainty exists, preserve whole-incarnation quarantine. Attached recovery defaults to verified replacement after unresolved uncertainty; reuse requires positively proven recovery or clean handoff, not a new lease. Owned replacement needs valid custody plus positive reclamation evidence; same-incarnation reuse also requires current custody and peer proof.

## 4. Failure-domain matrix

| Failure | Local settlement and authority | What cannot be inferred |
| --- | --- | --- |
| Missing target, rejected readiness or unsupported requirement | Rejected before dispatch if proven | No remote effect was attempted through that route; no claim of remote state |
| Pool loses local task | Unknown to caller if possible dispatch; Endpoint owns physical truth; retire session on unresolved resource publication | Endpoint did not necessarily stop |
| Session fails idle | Withdraw eligibility, revoke old local routes | Guest scopes were not necessarily finalized |
| Session fails active | Separate current attempt settlement; may be unknown | Cannot replay or resume merely by reconnecting |
| Guest reports completed Python exception | Completed error; apply explicit resource rules | Prior effects are not undone |
| Cursor advances then cannot encode | Terminal invalidation with bounded error if deliverable | Item cannot be replayed; cleanup may fail |
| Caller dies | Bound local settlement and owner cleanup; quarantine if unknown | Foreign computation may still execute |
| Owned OS launch receipt lost | Recover original immutable intent | No proof of absence or permission to launch again |
| Custody authority lost | Withdraw admission, quarantine locally | No unilateral reclamation or replacement permission |
| BEAM authority restarts | New routes/epochs; inspect declared owned stores | No automatic old handle restoration |

## Contract negotiation and upgrade boundary

A matching protobuf schema alone is insufficient. The authenticated handshake establishes a supported frame/body/capability profile before readiness; semantic operation namespaces and generated ABI are distinct. Close authority-bearing shapes on both sides; agree value domains and limits through shared fixtures. Compatible releases can use the same contract; incompatible releases must negotiate a supported combination or fail closed. Broader mixed-version support depends on tested implementations, not global version pins. See [evolution contracts](../evolution-contracts.md#4-contract-evolution-and-wire-compatibility).

## 5. Distributed authority profile

```mermaid
flowchart LR
    C[Caller on BEAM A] --> X[Future placement-aware Executor]
    X -. authenticated owner protocol .-> S[Service on BEAM B]
    S --> E[Endpoint owner]
    E --> G[Foreign Guest]
```

The diagram illustrates a future execution profile, not a supported node placement in the skeleton. The [functional core](12_functional_core.md) establishes the neutral boundary, and [distributed execution](../future/05-distributed-execution.md) defines remote owner sessions, placement, authority, admission, fencing, deadline propagation, partition and publication semantics, plus separate durable-work acceptance.

See [wire protocol and compatibility](10_wire_and_compatibility.md) for negotiation and framing.

Next: [Configuration, environments and generation](06_configuration_environment_and_generation.md).
