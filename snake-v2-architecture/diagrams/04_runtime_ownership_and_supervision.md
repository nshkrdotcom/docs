# Runtime ownership and supervision

This document explains where state lives, who owns it, and how the first monolith supervises its moving parts.

The most important rule in this architecture is:

> **Ownership and selection are not the same thing.**

A pool may select a worker. That does not mean the pool owns the worker’s resources, connection state, or process lifecycle.

---

## 1. High-level supervision view

```mermaid
flowchart TB
    Host["Host application supervisor"]

    Runtime["Snakepit runtime supervisor"]

    EndpointSup["Endpoint supervisors"]
    PoolSup["Pool supervisors"]
    BridgeApp["SnakeBridge composition app"]

    Host --> Runtime
    Host --> BridgeApp

    Runtime --> EndpointSup
    Runtime --> PoolSup

    EndpointSup --> LocalOwned["Local owned endpoint"]
    EndpointSup --> Attached["Attached endpoint"]
    EndpointSup --> Remote["Remote endpoint"]

    PoolSup --> PoolA["Pool A"]
    PoolSup --> PoolB["Pool B"]
```

This is intentionally a **composition** view. It shows the major supervised roles without overloading the diagram with every helper process.

---

## 2. Endpoint ownership model

```mermaid
flowchart LR
    subgraph Endpoint["One worker endpoint"]
        Conn["connection state"]
        Inc["worker incarnation identity"]
        Scopes["scope ownership / handle routing"]
        Invoke["direct invocation path"]
        Cleanup["cleanup / close / release path"]
    end

    Endpoint --> Conn
    Endpoint --> Inc
    Endpoint --> Scopes
    Endpoint --> Invoke
    Endpoint --> Cleanup
```

A worker endpoint owns the state for one guest incarnation.

That includes:

- its current connection/channel state,
- the identity of the worker incarnation it believes it is talking to,
- routing for scope-bound resources,
- and direct invocation plus cleanup against that worker.

---

## 3. Owned worker vs. attached worker

```mermaid
flowchart TB
    subgraph Owned["Owned worker"]
        Host1["Elixir authority"]
        Custodian["lifecycle custodian"]
        Endpoint1["worker endpoint"]
        Proc["Python process"]
        Host1 --> Custodian
        Host1 --> Endpoint1
        Custodian --> Proc
        Endpoint1 --> Proc
    end

    subgraph Attached["Attached worker"]
        Host2["Elixir authority"]
        Endpoint2["worker endpoint"]
        External["external operator"]
        Proc2["Python process"]
        Host2 --> Endpoint2
        External --> Proc2
        Endpoint2 --> Proc2
    end
```

### Why this distinction matters

For an **owned** worker, the Elixir side may:

- launch the worker,
- supervise the endpoint,
- keep durable launch/recovery records,
- and reclaim or replace the worker.

For an **attached** worker, the Elixir side may:

- connect,
- invoke,
- close the connection,
- quarantine the endpoint,
- and reject stale resources,

but it may **not** assume authority to terminate the OS process.

---

## 4. Pool ownership model

```mermaid
flowchart LR
    subgraph Pool["Pool coordinator"]
        Admission["admission limits"]
        Queue["pending requests"]
        Select["selection policy"]
        Affinity["scope affinity"]
    end

    Pool --> Admission
    Pool --> Queue
    Pool --> Select
    Pool --> Affinity

    Pool -. invokes .-> E1["endpoint A"]
    Pool -. invokes .-> E2["endpoint B"]
    Pool -. invokes .-> E3["endpoint C"]
```

A pool owns **selection state**, not **worker reality**.

That means a pool restart may lose:

- pending queue contents,
- temporary admission reservations,
- and some derived affinity state,

without implying:

- Python workers are dead,
- connections are dead,
- or guest objects are gone.

That separation is one of the most important architectural properties in the design.

---

## 5. Suggested detailed supervision tree

```mermaid
flowchart TB
    Root["Top-level app supervisor"]
    Root --> Pit["Snakepit supervisor"]
    Root --> Bridge["SnakeBridge supervisor"]

    Pit --> Registry["runtime registry / naming"]
    Pit --> Config["validated runtime configuration"]

    Pit --> Endpoints["endpoint supervisor"]
    Pit --> Pools["pool supervisor"]

    Endpoints --> OwnedPair["owned endpoint pair supervisor"]
    Endpoints --> AttachedEndpoint["attached endpoint supervisor"]

    OwnedPair --> Endpoint["worker endpoint process"]
    OwnedPair --> Custodian["lifecycle custodian process"]

    Pools --> Pool1["pool coordinator"]
    Pools --> Pool2["pool coordinator"]

    Bridge --> BuildTools["compiler / build tools"]
    Bridge --> GuestProfile["Python profile config"]
```

### Notes

- A **worker endpoint** is the state owner for one guest incarnation.
- A **custodian** owns durable lifecycle obligations for an owned worker.
- A **pool coordinator** owns queueing and selection.
- SnakeBridge does not need to own the execution topology.

---

## 6. State ownership summary

```mermaid
flowchart TB
    A["Snakepit.Core<br/>pure contracts and transition rules"]
    B["Worker endpoint<br/>connection, incarnation, scopes"]
    C["Pool coordinator<br/>admission, queue, affinity"]
    D["Custodian<br/>launch / reclaim obligations"]
    E["SnakeBridge runtime<br/>language lowering and handle semantics"]
    F["Python guest<br/>actual foreign objects and execution"]

    A --> B
    A --> C
    B --> D
    E --> B
    B --> F
```

### Read this carefully

- **Core** owns no live runtime state.
- **Endpoint** owns worker-facing runtime state.
- **Pool** owns only scheduling state.
- **Custodian** owns lifecycle obligations for owned workers.
- **SnakeBridge runtime** owns language semantics on the Elixir side.
- **Python guest** owns actual foreign objects.

---

## 7. Why this matters for later distribution

The cleanest later distributed design is not “ship today’s supervisor tree over BEAM distribution.” It is “move some authorities across node boundaries without changing what they mean.”

That only works if ownership is already explicit now.

---

## 8. What this document should let a reviewer answer

After reading this file, a reviewer should be able to answer:

- which process owns what,
- whether pools are wrongly claiming worker state,
- how local vs. externally managed workers differ,
- and whether the supervision layout makes sense for the first monolith.
