# System overview

This document gives the fastest complete mental model of the rebuild.

The architecture has four distinct views that must not be collapsed into one another:

1. **Logical architecture** — what the major responsibilities are.
2. **Source architecture** — how responsibilities become Mix project boundaries.
3. **Runtime architecture** — which OTP processes own which state and resources.
4. **Deployment architecture** — how the initial monolith is tied off now, and where later distributed BEAM composition would attach.

The first release is one BEAM application that can call Python workers:

- on the same machine,
- on another machine over gRPC,
- or under some external operator’s control.

That is still a **monolith** in the sense that the Elixir side is shipped and supervised as one welded application. It does **not** mean workers are local-only.

---

## 1. Big-picture architecture

```mermaid
flowchart LR
    App["BEAM application"]
    Bridge["SnakeBridge<br/>language semantics,<br/>binding generation,<br/>runtime lowering"]
    Core["Snakepit.Core<br/>canonical execution contracts"]
    Worker["Snakepit.Worker<br/>one worker endpoint"]
    Pool["Snakepit.Pool<br/>optional pool selection,<br/>queueing, affinity"]
    Grpc["Snakepit.GRPC<br/>network binding"]
    Py["Python guest<br/>runtime + objects + execution"]

    App --> Bridge
    Bridge --> Core

    Core --> Worker
    Core --> Pool

    Pool --> Worker
    Worker --> Grpc
    Grpc --> Py
```

### Reading this diagram

- **SnakeBridge** owns foreign-language meaning.
- **Snakepit.Core** owns the neutral execution contract.
- **Snakepit.Worker** owns one concrete worker endpoint.
- **Snakepit.Pool** is optional and sits *above* worker endpoints.
- **Snakepit.GRPC** is a communication binding, not the execution contract itself.
- **Python** is the first language integration, not the model for the whole architecture.

This split is meant to preserve one key rule:

> **Snakepit understands execution. SnakeBridge understands meaning.**

---

## 2. Initial monolith vs. future distributed system

```mermaid
flowchart TB
    subgraph Initial["Initial release: one BEAM monolith"]
        Host["Elixir composition app<br/>Snakepit + SnakeBridge"]
        Local1["Local Python worker"]
        Local2["Local Python worker"]
        Remote1["Remote Python worker"]
        Remote2["Externally managed Python worker"]
        Host --> Local1
        Host --> Local2
        Host --> Remote1
        Host --> Remote2
    end

    subgraph Future["Future release: distributed Elixir authorities"]
        NodeA["BEAM authority A"]
        NodeB["BEAM authority B"]
        NodeC["BEAM authority C"]
        W1["Python workers"]
        W2["Python workers"]
        W3["Python workers"]
        NodeA --> W1
        NodeB --> W2
        NodeC --> W3
        NodeA -. placement / routing / ownership protocol .- NodeB
        NodeB -. placement / routing / ownership protocol .- NodeC
    end
```

### What is already decided

The first release supports:

- direct calls to a worker endpoint,
- pooled calls across endpoints,
- local workers,
- remote workers,
- and attached externally managed workers.

### What is deliberately left open

The first release does **not** commit to:

- BEAM cluster membership strategy,
- distributed registry design,
- consensus for scheduler placement,
- or which Elixir node becomes the authority for remote resources.

Those are deferred **after** the initial local-or-remote worker execution model is made coherent.

---

## 3. Architecture in one sentence

**SnakeBridge lowers foreign-language calls into a neutral execution contract; Snakepit executes those calls against explicit worker targets, optionally through pools, using a transport binding that can reach local or remote workers.**

---

## 4. The key architectural commitments

### A. Direct execution is first-class
A call does not need to pass through a pool.

### B. Pools are optional policy components
A pool does admission, queueing, selection, and affinity. It is not the definition of execution.

### C. Worker ownership is separate from invocation
The same call path must work whether the Elixir side owns the worker process or not.

### D. Distribution is tied off at the core contract
The core contract must not assume a local GenServer target. It must carry explicit identity and authority information that can later cross node boundaries cleanly.

### E. Trace identity persists end to end
Trace identity belongs in the contract now, even in the initial monolith, so later distribution does not require a semantic redesign.

---

## 5. What to read next

- [Source graph and Weld composition](02_source_graph_and_weld.md)
- [Execution paths](03_execution_paths.md)
- [Runtime ownership and supervision](04_runtime_ownership_and_supervision.md)
- [Distribution and failure boundaries](05_distribution_and_failure_boundaries.md)
