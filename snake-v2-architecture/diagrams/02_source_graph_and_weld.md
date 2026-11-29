# Source graph and Weld composition

This document explains why the source decomposition exists and how it becomes the two welded products.

The source graph is designed to earn each Mix project boundary independently. The goal is not “many projects”; the goal is real dependency and reasoning boundaries that make both the monolith and later distributed composition easier to understand.

---

## 1. Source project graph

```mermaid
flowchart LR
    subgraph SnakepitRepo["snakepit repo"]
        PitCore["snakepit_core"]
        PitWorker["snakepit_worker"]
        PitGrpc["snakepit_grpc"]
        PitPool["snakepit_pool"]
        PitApp["snakepit"]
    end

    subgraph BridgeRepo["snakebridge repo"]
        BridgeRuntime["snakebridge_runtime"]
        BridgeCompiler["snakebridge_compiler"]
        BridgeApp["snakebridge"]
    end

    PitWorker --> PitCore
    PitGrpc --> PitCore
    PitPool --> PitCore
    PitApp --> PitCore
    PitApp --> PitWorker
    PitApp --> PitGrpc
    PitApp --> PitPool

    BridgeRuntime --> PitCore
    BridgeApp --> BridgeRuntime
    BridgeApp --> BridgeCompiler
```

---

## 2. Responsibilities by project

```mermaid
flowchart TB
    subgraph Pit["Snakepit projects"]
        A["snakepit_core<br/>pure contracts:<br/>targets, requests, outcomes,<br/>identity, traces, scopes"]
        B["snakepit_worker<br/>one worker endpoint:<br/>connection, incarnation,<br/>direct invocation, cleanup"]
        C["snakepit_grpc<br/>gRPC + Protobuf mapping:<br/>channels, framing,<br/>peer auth, transport errors"]
        D["snakepit_pool<br/>optional scheduling policy:<br/>admission, queueing,<br/>selection, affinity"]
        E["snakepit<br/>composition root:<br/>configuration, validation,<br/>supervision"]
    end

    subgraph Bridge["SnakeBridge projects"]
        F["snakebridge_runtime<br/>runtime lowering:<br/>Python arguments, handles,<br/>dynamic/generated calls"]
        G["snakebridge_compiler<br/>offline observation + IR:<br/>planning, code emission,<br/>verification"]
        H["snakebridge<br/>composition root:<br/>Python guest profile,<br/>build tools, integration"]
    end
```

### Why this split is earned

#### `snakepit_core`
This must remain usable by:

- a direct caller,
- a worker host,
- a pool,
- and a future remote authority.

It therefore stays pure and dependency-light.

#### `snakepit_worker`
A single endpoint must be usable without a pool. That is a real deployment and test boundary.

#### `snakepit_grpc`
Transport concerns should not drag gRPC and wire types into the pure execution contract.

#### `snakepit_pool`
Pool policy should be testable without Python, gRPC, or owned OS processes.

#### `snakepit`
This is the initial composition app. It is where the monolith gets assembled.

#### `snakebridge_runtime`
This is the bridge from foreign semantics into the neutral execution contract.

#### `snakebridge_compiler`
Offline observation, IR, planning, and emission are valuable without runtime startup or worker execution.

#### `snakebridge`
This is the initial composition root for the Bridge side.

---

## 3. What gets welded into what

```mermaid
flowchart TB
    subgraph Source["Source projects"]
        PitCore["snakepit_core"]
        PitWorker["snakepit_worker"]
        PitGrpc["snakepit_grpc"]
        PitPool["snakepit_pool"]
        PitApp["snakepit"]

        BridgeRuntime["snakebridge_runtime"]
        BridgeCompiler["snakebridge_compiler"]
        BridgeApp["snakebridge"]
    end

    subgraph Products["Welded Hex products"]
        FinalPit["snakepit<br/>flat product"]
        FinalBridge["snakebridge<br/>flat product"]
    end

    PitCore --> FinalPit
    PitWorker --> FinalPit
    PitGrpc --> FinalPit
    PitPool --> FinalPit
    PitApp --> FinalPit

    BridgeRuntime --> FinalBridge
    BridgeCompiler --> FinalBridge
    BridgeApp --> FinalBridge

    FinalBridge --> FinalPit
```

### Important point

The **source graph** and the **published product graph** are different views.

- In source, Bridge runtime depends on Pit core.
- In published form, SnakeBridge depends on the welded Snakepit product.

That is intentional. The initial products are welded monoliths for easy consumption, while the source tree retains the finer-grained boundaries needed for development, testing, and future composition.

---

## 4. Why not fewer projects?

A single project per repository is too coarse because it collapses:

- direct execution and pooling,
- transport and contract,
- runtime and compiler,
- worker host and composition app.

That makes the initial monolith harder to reason about and makes future distributed composition harder to extract.

---

## 5. Why not more projects?

More boundaries would start to cost too much unless a consumer actually needs them. For example:

- a standalone Hex package just for common contracts,
- a separate package just for worker lifecycle providers,
- a separate package just for Python guest support,

may eventually become justified, but are not yet obviously earned for the initial rebuild.

The current split aims for the minimum boundaries that make the architecture explicit and reviewable.

---

## 6. The decomposition question reviewers should answer

The right critique here is not “could this be split more?” but:

> **Which of these boundaries are real dependency or supervision boundaries, and which are merely organizational?**

That is the key question this diagram set should let a reviewer answer quickly.
