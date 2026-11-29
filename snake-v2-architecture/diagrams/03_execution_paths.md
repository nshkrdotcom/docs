# Execution paths

This document shows how the same SnakeBridge binding can target three different execution arrangements:

1. one explicit worker directly,
2. one worker chosen by a pool,
3. one remote or externally managed worker over the network.

The core architectural requirement is that these are three ways to use the same execution contract, not three unrelated systems.

---

## 1. One call, three target forms

```mermaid
flowchart TB
    Binding["Generated or dynamic SnakeBridge binding"]
    Lower["Bridge runtime lowering<br/>arguments -> neutral operation"]
    Target{"Execution target kind"}

    Direct["Direct target<br/>one explicit worker endpoint"]
    Pool["Pool target<br/>named selector over workers"]
    Custom["Custom target<br/>application-defined selection / routing"]

    Binding --> Lower
    Lower --> Target
    Target --> Direct
    Target --> Pool
    Target --> Custom
```

### Key idea

The public API is built around an **explicit target**, not a local GenServer name.

That target represents invocation and resource authority. A local adapter may internally use a GenServer or supervisor-managed process, but the caller-facing contract cannot require that.

---

## 2. Direct call to one worker

```mermaid
sequenceDiagram
    participant App as BEAM app
    participant Bridge as SnakeBridge runtime
    participant Endpoint as Snakepit.Worker endpoint
    participant Channel as Snakepit.GRPC
    participant Guest as Python worker

    App->>Bridge: generated_binding(target, args, opts)
    Bridge->>Bridge: lower to neutral operation
    Bridge->>Endpoint: invoke(target, request)
    Endpoint->>Channel: send request
    Channel->>Guest: gRPC request
    Guest-->>Channel: response / error / unknown boundary
    Channel-->>Endpoint: mapped outcome
    Endpoint-->>Bridge: outcome
    Bridge-->>App: value / resource / error
```

### What this path proves

- No pool is required.
- A direct endpoint is a first-class execution path.
- The endpoint owns per-worker serialization/concurrency and state for its guest incarnation.

---

## 3. Application-managed set of explicit workers

```mermaid
flowchart LR
    App["Application code"]
    W1["Worker endpoint A"]
    W2["Worker endpoint B"]
    W3["Worker endpoint C"]

    App --> W1
    App --> W2
    App --> W3
```

This is intentionally simple. An application may:

- start several worker endpoints,
- supervise them however it wants,
- and choose among them without using any pool at all.

That matters because it proves the architecture supports “many workers” without making “the built-in pool” the only way to get them.

---

## 4. Pool-selected call

```mermaid
sequenceDiagram
    participant App as BEAM app
    participant Bridge as SnakeBridge runtime
    participant Pool as Snakepit.Pool
    participant Endpoint as Snakepit.Worker endpoint
    participant Guest as Python worker

    App->>Bridge: generated_binding(pool_target, args, opts)
    Bridge->>Bridge: lower to neutral operation
    Bridge->>Pool: submit(request)
    Pool->>Pool: admission + selection + affinity
    Pool->>Endpoint: invoke(request)
    Endpoint->>Guest: execute via configured binding
    Guest-->>Endpoint: reply
    Endpoint-->>Pool: settled outcome
    Pool-->>Bridge: settled outcome
    Bridge-->>App: result
```

### What the pool actually owns

A pool owns:

- admission,
- queueing,
- selection,
- optional affinity for scoped work,
- and its own OTP coordination state.

A pool does **not** own:

- Python process semantics,
- transport wire format,
- or the meaning of the foreign-language operation.

---

## 5. Remote or externally managed worker

```mermaid
sequenceDiagram
    participant App as BEAM app
    participant Bridge as SnakeBridge runtime
    participant Endpoint as Snakepit.Worker endpoint
    participant Channel as Snakepit.GRPC client
    participant Remote as Remote Python worker
    participant Ext as External operator

    Ext->>Remote: start / supervise / replace
    App->>Bridge: generated_binding(target, args, opts)
    Bridge->>Endpoint: invoke(request)
    Endpoint->>Channel: send request over network
    Channel->>Remote: gRPC request
    Remote-->>Channel: reply or connection loss
    Channel-->>Endpoint: mapped transport outcome
    Endpoint-->>Bridge: outcome
    Bridge-->>App: value / error / unknown
```

### What changes in this path

The Elixir application may have **no authority to kill or reclaim** the worker process.

That means the design must separate:

- request settlement,
- connection state,
- worker identity,
- and OS/process ownership.

---

## 6. Common vs. path-specific concerns

```mermaid
flowchart TB
    subgraph Common["Common to all execution paths"]
        C1["request identity"]
        C2["trace identity"]
        C3["deadline budget"]
        C4["neutral outcome semantics"]
        C5["resource / scope identity"]
    end

    subgraph PoolOnly["Pool-only concerns"]
        P1["admission"]
        P2["queueing"]
        P3["worker selection"]
        P4["affinity"]
    end

    subgraph BindingOnly["Binding-only concerns"]
        B1["gRPC channel"]
        B2["peer auth"]
        B3["wire framing"]
        B4["transport errors"]
    end

    subgraph LanguageOnly["Language-only concerns"]
        L1["Python argument semantics"]
        L2["object handles"]
        L3["reflection / descriptors"]
        L4["runtime lowering"]
    end
```

This distinction is the whole reason the decomposition exists.

---

## 7. Distributed tie-off point

The target contract should already carry enough identity to support later distribution. At minimum, that means a target can include:

- authority identity,
- optional node identity,
- endpoint or selector identity,
- and trace identity.

In the initial monolith, the optional node field defaults to local. That keeps current use clean while making the boundary explicit.

---

## 8. What this document should let a reviewer answer

After reading this file, a reviewer should be able to answer:

- Can the same binding reach a standalone worker, a pooled worker, and a remote worker?
- Is a pool optional rather than mandatory?
- Are worker ownership and invocation separate?
- Is there a clear contract that can later cross node boundaries?
