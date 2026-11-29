# Distribution and failure boundaries

This document ties off the initial monolith cleanly while making future distributed composition possible.

It focuses on:

- authority,
- identity,
- traces,
- failures,
- and what is deliberately not yet distributed.

---

## 1. Initial authority model

```mermaid
flowchart LR
    Caller["caller process"]
    Bridge["SnakeBridge runtime"]
    Target["execution target"]
    Authority["local Elixir authority"]
    Endpoint["worker endpoint"]
    Guest["Python worker"]

    Caller --> Bridge
    Bridge --> Target
    Target --> Authority
    Authority --> Endpoint
    Endpoint --> Guest
```

In the initial release, the Elixir authority is local. The worker may be local or remote.

That means the first distributed boundary is **between Elixir authority and Python worker**, not yet between multiple Elixir authorities.

---

## 2. Future authority model

```mermaid
flowchart TB
    Caller["caller"]
    Bridge["SnakeBridge runtime"]

    subgraph A["BEAM authority A"]
        PoolA["pool / endpoint authorities"]
    end

    subgraph B["BEAM authority B"]
        PoolB["pool / endpoint authorities"]
    end

    W1["Python workers"]
    W2["Python workers"]

    Caller --> Bridge
    Bridge --> A
    A -. routed target / delegated authority .-> B
    A --> W1
    B --> W2
```

### Important point

The later distributed system does not mean “every process can talk to every worker however it wants.”

It means some authority currently local to one runtime composition may later live elsewhere.

---

## 3. Identity and trace propagation

```mermaid
flowchart LR
    Req["request_id"]
    Attempt["attempt_id"]
    Trace["trace_id"]
    Target["target identity"]
    Scope["scope identity"]
    Worker["worker / incarnation identity"]

    Req --> Attempt
    Trace --> Attempt
    Target --> Attempt
    Scope --> Attempt
    Worker --> Attempt
```

### Why these identities are separate

- **request_id** — the logical request from the caller’s perspective.
- **attempt_id** — one concrete execution attempt.
- **trace_id** — end-to-end observability correlation.
- **target identity** — where the request is intended to go.
- **scope identity** — the guest resource context, if any.
- **worker/incarnation identity** — which concrete guest instance handled or owns the resource.

A distributed design becomes much harder later if these are collapsed now.

---

## 4. Failure domains

```mermaid
flowchart TB
    subgraph CallerDomain["Caller domain"]
        Caller["caller process"]
    end

    subgraph PoolDomain["Pool domain"]
        Pool["pool coordinator"]
    end

    subgraph EndpointDomain["Endpoint domain"]
        Endpoint["worker endpoint"]
        Conn["connection/channel"]
    end

    subgraph WorkerDomain["Worker domain"]
        Guest["Python worker"]
    end

    Caller --> Pool
    Pool --> Endpoint
    Endpoint --> Conn
    Conn --> Guest
```

Each of these can fail independently:

- caller dies,
- pool coordinator dies,
- endpoint dies,
- connection drops,
- worker dies or is replaced.

The design must specify what each failure means for:

- in-flight requests,
- scopes and handles,
- cleanup obligations,
- and whether the outcome is definite or unknown.

---

## 5. Outcome model

```mermaid
stateDiagram-v2
    [*] --> Submitted
    Submitted --> Rejected: refused before dispatch
    Submitted --> Dispatched: accepted by target
    Dispatched --> Completed: validated reply
    Dispatched --> Unknown: execution may have occurred,\noutcome not proven
    Rejected --> [*]
    Completed --> [*]
    Unknown --> [*]
```

The essential architectural commitment is:

> **Unknown is a first-class outcome.**

That is what prevents timeout, connection loss, or cancellation from being misrepresented as “definitely did not run.”

---

## 6. Resource validity after failure

```mermaid
stateDiagram-v2
    [*] --> Valid
    Valid --> Closing: close requested
    Valid --> Invalid: worker replaced / scope invalidated
    Closing --> Closed: acknowledged cleanup
    Closing --> Invalid: connection loss or replacement
    Closed --> [*]
    Invalid --> [*]
```

A resource handle is not “just data.” Its validity depends on:

- its owning scope,
- the worker incarnation,
- the endpoint’s belief about that incarnation,
- and the authority’s cleanup / replacement rules.

---

## 7. Initial tie-off for distributed BEAM

```mermaid
flowchart TB
    Core["Snakepit.Core contract"]
    LocalNode["node: local (default now)"]
    FutureNode["node: explicit authority placement (future)"]

    Core --> LocalNode
    Core -. same contract later .-> FutureNode
```

The tie-off point should be small and explicit:

- carry optional node/authority identity in the core target contract,
- default it cleanly for the monolith now,
- and avoid implementing distributed BEAM machinery before it is earned.

That is the right kind of future-proofing: **semantic preparation, not speculative mechanism**.

---

## 8. Review questions this document is meant to provoke

1. Is the authority boundary explicit enough for later BEAM distribution?
2. Are trace and request identities separated correctly?
3. Are failure outcomes defined precisely enough?
4. Does the design distinguish connection loss from worker death?
5. Is the initial monolith tied off without baking in locality assumptions?

If the answer to those questions is “yes,” then the architecture is likely decomposed at the right level for the rebuild.
