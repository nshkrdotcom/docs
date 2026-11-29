# Distributed Snakepit execution

[System architecture](../README.md) · [Future capabilities](README.md) · [Functional core](../diagrams/12_functional_core.md) · [Failure boundaries](../diagrams/05_distribution_and_failure_boundaries.md)

## 1. Scope and profile boundary

Distributed execution extends Snakepit's effectful authority-resolution and service-ingress boundary across BEAM nodes. The initial profile has local BEAM authority and supports remote foreign guests through Binding. The distributed profile additionally permits an application on one BEAM node to invoke an endpoint or pool whose authority resides on another. It is language-neutral and is not a SnakeBridge-specific cluster manager.

Three independent levels of functionality are distinguished:

| Profile | Capability | Guarantee |
| --- | --- | --- |
| Local authority with network guest | Local Executor, local Endpoint/Pool, remote authenticated guest | Skeleton synchronous execution and scoped resources |
| Distributed synchronous authority | Remote authority placement and owner-session routing | Same correlated outcomes, resource affinity and bounded invocation semantics across BEAM nodes |
| Durable distributed jobs | Persisted acceptance, job state, results and explicit recovery | A separate submission/status/result contract; no transparent upgrade of synchronous invocation |

Distributed synchronous execution does not require durable jobs, shared guest heaps, a global scheduler, global resource registry, consensus service or a replicated Pool. Membership, deployment orchestration and any strong claim/fencing service are host-selected integrations. The profile cannot promise failover if those integrations cannot establish exclusive authority.

## 2. Placement and source ownership

```mermaid
flowchart LR
    subgraph A[BEAM A: caller authority]
        App[Application / Bridge Context] --> X[Placement-aware Executor]
        X --> Own[Local owner-session adapter]
        X --> Resolve[Host placement resolver]
    end
    subgraph B[BEAM B: execution authority]
        In[Authenticated remote service ingress] --> R[Local authority resolver]
        R --> P[Optional local Pool]
        R --> E[Endpoint]
        P --> E
        E --> T[Binding]
        E --> C[Lifecycle / custody if owned]
    end
    Own <-->|bounded owner protocol| In
    Resolve -. route for logical authority .-> In
    T <-->|guest protocol| G[Guest on any supported host]
    C -. verified containment .-> G
```

The diagram defines roles in the future effect shell, not new required Mix projects or one process per call. A distributed Executor implements the existing `Core.Executor` operations. The remote ingress resolves a registered local `Core.Service`; service handles, Registry names, task refs, local PIDs and local Publication closures never cross the node boundary as data. Worker owns the Endpoint and admission; Pool owns its local queue/reservations; gRPC or another binding owns the foreign transport; Lifecycle/provider owns verified OS custody. Guest owns the foreign heap. SnakeBridge Runtime consumes the same Executor port and generated bindings retain the same Python descriptor ABI.

`Target.authority_id` names the logical authority, `selector` identifies the requested worker/pool/custom service, and `node` is a portable placement label. A trusted host resolver maps it to an authenticated route. A placement label is not a credential, a foreign host address or proof of current authority. `:local` resolves within the selected local runtime. Remote placements require an explicit supporting executor. Discovery and routing failure are reported distinctly from a proven non-dispatch or an uncertain submitted operation.

## 3. Identity, authentication and ownership

The remote service protocol requires its own versioned contract and trust model. It is not the Python guest wire protocol. The transport must authenticate the caller authority/principal and destination authority, authorize operations and resource use, bound input and replay exposure, and protect confidentiality/integrity according to deployment policy. BEAM node visibility, a node cookie, a string owner ID or a matching trace ID alone does not establish application-level owner authorization.

| Identity or evidence | Required meaning |
| --- | --- |
| Logical authority and placement | Routing destination; independent of current process and guest network location |
| Authority epoch | Fences a particular routing/admission generation; fresh epoch cannot clear guest uncertainty |
| Worker ID / incarnation | Actual execution owner and foreign incarnation; no migration by changing routing labels |
| Foreign binding/session | Current guest lease and transport; not the inter-BEAM owner session |
| Remote owner session | Authenticated caller principal, revocable owner association and bounded lifetime; issued and validated by the owning authority |
| Request / attempt / selection | Correlated logical operation, semantic attempt and routing decisions; not automatically a durable deduplication key |
| Scope / handle / generation | Exact resource membership, original owner and affinity; not a bearer permission by itself |
| Publication correlation | Original owner session, request/attempt, scope/export identity and deadline; no proxy confirmation |
| Observation token / source epoch / sequence | Fences advisory eligibility snapshots and invalidates stale caches |

The caller's local PID is monitored only at the caller-side adapter. The owning authority has its own trusted local representation of the remote owner, scoped to the authenticated owner session. Remote ingress supplies this representation to the local Service; it must not trust a request-supplied `:caller` PID. Any local proxy used for monitoring is tied to the remote owner session and revoked upon definitive abandonment or expiry. It must not outlive or impersonate the originating owner. Owner IDs are correlation data; authorization comes from the authenticated session, owner association, current fences and scope checks. Delegation or transfer is unsupported until an explicit contract exists.

## 4. Invocation, admission and deadlines

```mermaid
sequenceDiagram
    participant C as Caller on A
    participant X as Distributed Executor
    participant I as Ingress on B
    participant E as Endpoint on B
    participant G as Guest
    C->>X: Target + Request + local deadline
    X->>X: Resolve authority; authenticate owner route
    X->>I: Owner session, request/attempt, remaining duration
    I->>I: Validate identity, authorization, bounds, remaining budget
    I->>E: Local Service call with trusted local owner association
    E->>E: Final fence, scope, readiness, requirements and admission
    alt Proven non-dispatch
        E-->>I: Correlated rejection
        I-->>X: Validated rejection
    else Admitted
        E->>G: Fenced guest operation
        G-->>E: Terminal reply if available
        E-->>I: Correlated outcome or resource publication
        I-->>X: Authenticated delivery
    end
    X-->>C: One caller settlement
```

If a Pool is selected, its ordinary bounded queue/selection runs on the owning BEAM authority. A future cross-authority selector may rank remote structural observations, but it must not grant execution capacity. Any local reservation remains accounting only. Endpoint performs one atomic final check. Direct, pooled and scoped work use the same outcome rules. Scoped work, scope creation and cleanup are not reselected to a different worker. Independent pools do not promise global fairness.

Allocate request and attempt identities once at the appropriate effect boundary, preserve them through forwarding, and give selection observations their own identity. A safe unscoped reselection requires authenticated, correlated positive non-dispatch evidence and an untried eligible candidate, within the original finite budget. Unknown, completed, scoped and scope-creating attempts are never automatically resubmitted. Request IDs alone do not establish exactly-once execution.

Each node measures elapsed time with its own monotonic clock; do not send absolute local clock readings as a shared deadline. Reduce the remaining budget at each queue/forwarding stage, enforce local bounded wait and keep the origin's original deadline as its ultimate caller-delivery limit. Network delay cannot be perfectly accounted for without additional timing assumptions; neither receiver-side expiry nor origin timeout proves the other side stopped. The remote protocol must document transit allowance and bounded validity, and classify ambiguous delivery conservatively. Connection/owner-session negotiation has separate finite budgets and may not reset an invocation budget.

## 5. Resource affinity and publication

```mermaid
sequenceDiagram
    participant C as Original owner on A
    participant X as Caller-side owner adapter
    participant I as Ingress on B
    participant E as Endpoint on B
    participant G as Guest
    C->>X: Open scope or resource-producing operation
    X->>I: Authenticated owner session and operation IDs
    I->>E: Local owner-bound request
    E->>G: Fenced invocation
    G-->>E: Committed scoped export
    E-->>I: Local Publication pending owner confirmation
    I-->>X: Bounded portable result and publication correlation
    X-->>C: Deliver pending result to originating call
    C->>X: Owner-side receipt / confirmation
    X->>I: Authenticated correlated confirmation
    I->>E: Confirm under same local owner association
    alt Valid before abandonment / expiry
        E-->>I: Confirmed
        I-->>X: Confirmed
        X-->>C: Return usable resource descriptor
    else Lost, rejected or uncertain confirmation
        E->>E: Retire session if publication remains unresolved
        X-->>C: Unknown publication; no usable token
    end
```

The diagram specifies a required protocol property, not an implemented remote Publication struct. The adapter must preserve the original caller through every forwarding hop; it must not confirm merely because ingress or a remote task received a result. The origin exposes a resource as usable only at its confirmed API boundary. A lost final acknowledgment is not proof that the original owner acquired a usable resource. The protocol needs a positive terminal delivery or abandonment resolution; if that cannot be established, retire the affected session. Conservative bounded owner-session retirement is the default. A separately qualified owner-correlated lookup/release protocol may later resolve individual publications without retiring all resources.

Scope operations resolve by the original authority/epoch, worker/incarnation and exact scope/owner association. A pool name, node relocation or replacement worker does not change this affinity. Cleanup of old scopes remains routed to their original owner while that owner can validly act; otherwise revoke local usability and preserve unresolved obligations. A resource token is not a serialized Python object or proof of access. Remote owner loss triggers the same scoped cleanup/uncertainty handling as local owner loss, with the remote owner's lease and authentication as additional evidence.

## 6. Advisory observations and partition behavior

A distributed observation adapter can expose the optional local Executor `describe`, `subscribe` and `unsubscribe` callbacks to the local consuming Pool. Translate remote observation identity into effect-local subscription tokens and source monitors; never transmit a remote PID/ref as a portable capability. On loss, invalidate the cached descriptor; on reconnect, establish a new observation source/token and baseline snapshot. Ignore stale epoch/token/sequence events. Eligibility updates carry bounded structural facts, not per-RPC capacity claims. Remote eligibility is advisory and may be stale even while a connection looks healthy.

| Event | Caller-visible rule | Authority rule |
| --- | --- | --- |
| Placement absent before submission | Rejected only when no dispatch is established | No execution or reservation claim at absent target |
| Transport loss after possible submission | Unknown unless a valid matching terminal or positive non-dispatch proof exists | Original Endpoint may still execute; do not replay |
| Origin timeout or owner process death | No later successful caller delivery on that attempt | Revoke/expire owner session; bound cleanup; uncertainty persists |
| Remote owner-session expiry | Resource route unavailable | Revocation, cleanup and quarantine as needed; expiry does not prove foreign cessation |
| Remote eligibility source lost | Remove advisory eligibility | Endpoint's physical authority is unchanged |
| Execution authority node restarts | Old epoch/resource routes invalid | Recover custody; require positive guest evidence or replacement before readmission |
| Network partition splits authorities | No automatic transfer or same-incarnation readmission | Both sides must respect exclusive claims; without evidence fail closed |
| Guest lease lost independently | Same guest outcome/cleanup rules as local execution | Remote owner-session health cannot prove guest safety |

## 7. Authority transfer, replacement and custody

```mermaid
flowchart TD
    Need[Move or replace execution authority] --> Withdraw[Withdraw old admission]
    Withdraw --> Check{Positive exclusive authority and old-owner resolution?}
    Check -->|no| Hold[Unavailable; retain obligations]
    Check -->|yes| Clean{Verified quiescence and clean handoff?}
    Clean -->|yes| Reuse[New authority epoch and new authenticated guest session]
    Clean -->|no| Retire[Authorized reclamation or external verified replacement]
    Retire --> Verify{Positive evidence of new incarnation?}
    Verify -->|no| Hold
    Verify -->|yes| Reuse
    Reuse --> Ready[Peer proof, negotiation, warmup, approval]
    Ready --> Admit[New admission; old scope tokens invalid]
```

Placement transfer is not custody transfer. Only the authorized lifecycle provider may reclaim the actual owned containment, under a valid exclusive recovery-store claim and original recorded identity. A remote attached endpoint grants no reclamation authority. A new BEAM epoch, new service registration, node-down notice, lock expiration or new guest lease cannot prove that previous execution stopped. Host-coordination mechanisms must provide the required authority fencing at the controlled resource, not simply select a leader. If no such guarantee exists, do not transfer authority or reuse the incarnation. Verified replacement remains the default after unresolved uncertainty. Clean voluntary handoff or separately qualified positive recovery may retain a guest only after the lifetime and custody contracts are satisfied. Old scopes are revoked, not moved.

## 8. Durable jobs and resumption

Durable jobs extend beyond distributed synchronous invocation. Their distinct submission contract requires persistent acceptance identity, authorized result ownership and retrieval, status/progress, retention, cancellation semantics, crash recovery and explicit replay policy. A job can contain application-level checkpoints or idempotent operations, but arbitrary Python state cannot be reconstructed from a trace, request ID or timeout. Durable acceptance is not a confirmed Python side effect; durable result publication is not automatic heap migration.

```mermaid
flowchart LR
    Client[Job client] --> Submit[Explicit durable submit]
    Submit --> Store[Durable acceptance / job state owner]
    Store --> Runner[Authorized job runner]
    Runner --> Exec[Ordinary Executor / Endpoint]
    Exec --> Result[Correlated effect outcomes]
    Result --> Store
    Client -->|status / result / cancel| Store
```

This is a future application/job-control profile. Its persistence and coordination choices depend on declared durability, delivery and failover guarantees. It may invoke the neutral execution ports but must not alter synchronous `Outcome` semantics or place a generic ledger in Core. Cancellation is an explicit requested/confirmed/unknown lifecycle, not a promise of arbitrary interruption.

## 9. Qualification of a distributed profile

| Case | Required behavior |
| --- | --- |
| Local and remote placement | Same invocation and scoped resource semantics; local executor rejects unsupported placement |
| Untrusted or stale owner/session/authority | No invocation or resource access; no process-local metadata accepted from the wire |
| Lost request, terminal or publication confirmation | Correct rejected/unknown boundary; no duplicate effect, false success or inaccessible usable export |
| Partition before/after admission | No authority transfer from mere membership loss; no automatic uncertain replay |
| Stale observation and competing selectors | Cache invalidated; Endpoint enforces physical capacity once |
| Owner death, timeout and session expiry | Original resource association retained until resolved/revoked; no inferred cessation |
| Node restart and authority transfer | Old routes fenced; verified custody and positive quiescence/replacement before new admission |
| Multi-hop deadlines | No reset of original caller budget; bounded forwarding and conservative transit handling |
| Independent transports and Python guests | BEAM placement protocol distinct from guest binding and semantic ABI |
| Durable job acceptance and recovery, if supported | Separate persisted acceptance/result state, authorized retrieval and explicit effect/replay guarantees |

All supporting profiles retain the [skeleton safety invariants](../requirements.md#cross-cutting-safety-requirements) and [lifetime contracts](../evolution-contracts.md). There is no requirement to implement distributed coordination, a durable job store or alternative execution profiles in the local skeleton.
