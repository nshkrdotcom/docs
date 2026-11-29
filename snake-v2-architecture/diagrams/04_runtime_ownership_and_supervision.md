# 04 — Runtime ownership and supervision

**Reading guide:** functional and state diagrams specify target contracts; the source alignment note identifies the current implementation subset and proof limits.

[Architecture index](../README.md) · [Decisions](../decisions.md)

## 1. OTP composition and stable references

```mermaid
flowchart TD
    Host[Host supervisor] --> RT[Snakepit.Runtime: rest_for_one]
    RT --> REG[Runtime-specific Registry]
    RT --> CHILD[Runtime.Children: one_for_one]
    REG -. symbolic via name .-> CHILD
    CHILD --> ATT[Attached Endpoint]
    CHILD --> OWN[Owned pair: one_for_all]
    OWN --> C[Lifecycle custodian]
    OWN --> E[Owned Endpoint]
    CHILD --> P1[Pool A]
    CHILD --> P2[Pool B]
    ATT --> AT[Endpoint task supervisor]
    E --> ET[Endpoint task supervisor]
    P1 --> PT[Pool task supervisor]
    C -. durable records .-> Store[Exclusive declared recovery store]
```

The monitored gRPC Session belongs to its endpoint connection and independently renews its lease while an invocation is active. It is not a second endpoint authority. Guest may be external to this tree. The diagram separates supervision edges from ownership/registration. Explicitly named Runtime/Registry instances allow isolated tests, scripts or host topologies. `Runtime.Ref{authority_id, registry}` is symbolic; `Runtime.Children` is registered as `{:via, Registry, {registry, :runtime_children}}`. Re-resolve current processes rather than cache a child-supervisor PID across `rest_for_one` restarts. No dynamic atom creation from user IDs. `Context.executor_options` and local management options select the resolver.

Loss of Registry restarts dependent children. Loss of one pool does not invalidate all workers. Loss of either half of an owned pair invalidates their joint authority; durable recovery obligations survive the process tree. An attached Endpoint restart also cannot reset incarnation safety: replacement is default after uncertainty; clean handoff or qualified recovery requires positive evidence at the guest/recovery authority. A supervisor exit is not containment evidence. No extra telemetry GenServer, scope process, session mirror or object registry is needed.

## 2. Owned versus attached: lifecycle boundary

```mermaid
flowchart LR
    subgraph Owned[Owned verified containment]
        LC[Lifecycle custodian] --> PR[Lifecycle.Provider]
        PR --> Int[Atomically publish versioned intent]
        Int --> Unit[Launch exact Systemd containment]
        Unit --> Peer[Verify executing peer belongs to launch]
        Unit --> E[Inspect / reclaim with evidence]
        E --> Proof{Positive absence / gone?}
        Proof -->|yes| Retire[Resolve obligation]
        Proof -->|no| Hold[Retain record; quarantine]
    end
    subgraph Attached[External ownership]
        OP[External operator] --> GP[Guest process]
        EP[Endpoint] <-->|session only| GP
        EP --> Local[Disconnect / revoke / quarantine]
    end
```

An attached endpoint has no OS kill authority, regardless of whether its guest is on loopback or across the network. A Systemd-owned workload is identified by durable intent and manager-domain containment identity. Owned readiness additionally requires authenticated peer-to-launch proof. Containment of one process cannot justify admission or reclamation claims for an unrelated connected peer. The current provider targets the Systemd system manager (254+, unified cgroup v2, controller rights and supported account). Resource limits and positive no-job/empty-cgroup or absence evidence are required. An optional user manager or future provider is viable only with equivalent proof. Bare Ports and process groups cannot prove absence of escaped descendants and must not implement the owned `:gone` contract.

## 3. Recovery-store authority

```mermaid
flowchart TD
    Start[Explicit lifecycle store declaration] --> Exclusive[Deployment guarantees exclusive custody]
    Exclusive --> Rec[Reconcile every declared store before workers]
    Rec --> Launch[Persist intent, launch, inspect]
    Launch --> Active[Retain custody through workload lifetime]
    Active --> Loss{Authority still valid?}
    Loss -->|yes| Ret[Authorized retirement / recovery]
    Loss -->|no| Q[Withdraw admission; quarantine; retain record]
    Q --> Next[Recovery only by authorized holder]
    Ret --> Done[Positive reclamation resolves obligation]
```

Stores outlive desired worker lists. Declare empty stores until recorded workloads are positively retired. Unit identity initially derives from a versioned hash of `{store_namespace, intent.id}`; the resolved original identity and algorithm version are persisted and used for subsequent reconciliation, even after compatible product upgrades; distinct stores within a manager domain need distinct stable namespaces and canonical recovery locations. The composition detects local duplicates, not arbitrary external aliases. `authority_check` is an optional deployment predicate, not an atomic lock. Explicit authority loss stops unilateral reclamation. A provider may implement a stronger lifetime claim without changing the worker interface, but no native BEAM flock or distributed lease is assumed. Already accepted OS actions cannot be undone by a local notification.

`inventory/1` is read-only. Recovery and ordinary status must not implicitly stop workloads. A missing record, stopped BEAM task or missing launch receipt is not proof of descendant absence. Unknown/incompatible records remain preserved and block unsafe mutation; positively retired records alone may be removed. See [custody and upgrade](../evolution-contracts.md#3-durable-custody-and-upgrade).

## 4. Local scope routes and cleanup truth

```mermaid
flowchart LR
    Caller[Original caller monitor] --> EP[Endpoint scope association]
    EP --> ID[Portable scope / handle fences]
    ID --> Guest[Guest-owned strong references]
    Pool[Pool affinity] -. route only .-> EP
    Sess[Binding session] -. loss event .-> EP
    EP -->|confirmed close| Done[Remove local scope]
    EP -->|healthy pre-dispatch rejection| Keep[Preserve live owner and scope]
    EP -->|unknown / dispatched cleanup failure| Q[Quarantine incarnation]
    Q --> Unresolved[Bounded unresolved cleanup diagnostics]
```

Owner death initiates cleanup through the endpoint; an ownerless scope is not restored as an ordinary live route. Quarantine or idle session loss revokes local access while retaining unresolved cleanup diagnostics (`cleanup_status`, `unresolved_cleanup_count`). Count is not a remote-resource census or proof of collection. The guest is the only object authority. There is no duplicated pool scope table or per-handle host mirror. An unresolved resource reply is retired with its session by default even if physical completion is known. Pending publication remains Endpoint-owned, correlated with original owner and operation, never a Pool object mirror. Session loss while active withdraws future eligibility immediately but does not overwrite a separately established completion. Resource lifetime and outcome certainty are independent.

## 5. Process and state ownership at a glance

| Owner | State | Restart/loss effect |
| --- | --- | --- |
| Runtime composition | Registry and configured topology | Local resolution uses symbolic name; old scope epochs do not revive |
| Endpoint | Binding identity, active attempt, owner monitors, scope routes, structural subscribers, drain state | Revoke lost routes; unsafe incarnation cannot become eligible through restart |
| Pool | Derived eligibility, queue, reservations, local dispatch tasks | Lose only pool accounting; active outcome may become unknown |
| Session | Channel, lease fence, renewal | Notify Endpoint; no independent resource claims |
| Lifecycle | Original intent/receipt and recovery status | Recover via explicit authorized store and positive proof |
| Guest | Serial execution, scopes, objects, pending export transaction | No automatic restoration after replacement; keep unsafe-incarnation and cleanup evidence across host session changes |

Observability is synchronous, injected and best-effort; leaves do not depend on Telemetry. Standard composition emits ordinary telemetry events and retains causal context. Handlers must be fast; diagnostics must not grant permission or alter settlement.

Next: [Distribution and failure boundaries](05_distribution_and_failure_boundaries.md).

### Current implementation and proof boundary

The source now has Endpoint-owned pending `Publication`, the original-owner confirmation path, guest unsafe-incarnation retention, and a launch-specific Lifecycle secret. Owned gRPC Hello authenticates possession of the unit credential and fences identity before readiness. Systemd intent publication uses a private synced pending file, non-overwriting link and directory sync; records carry explicit format/algorithm and original unit/cgroup identity. This is the concrete initial subset of the ownership diagram, not a proof of actual manager isolation or compatible-release recovery. Native restart/drain and Systemd tests remain unexecuted; alternate binding abandonment and record reconstruction need review. See [current interfaces](../current-interfaces.md) and [R09–R11](../remediation-plan/02-guest-runtime-custody.md).
