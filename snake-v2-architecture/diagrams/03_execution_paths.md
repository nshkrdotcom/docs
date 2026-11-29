# 03 — Execution paths

[Architecture](../README.md) · [Diagram atlas](README.md) · [Interfaces](../interfaces.md) · [Architecture contracts](../decisions.md)

## 1. Invocation and target resolution

Snakepit provides a single neutral execution contract for direct, pooled and custom services. SnakeBridge lowers a dynamic Python call or generated descriptor into that contract. Service selection is independent of Python semantics, guest network placement and operating-system custody.

```mermaid
flowchart TD
    subgraph Bridge[SnakeBridge]
        F[Dynamic call or generated binding] --> R[Context and Runtime]
        R --> L[Validate descriptor and lower Python operation]
    end
    subgraph Core[Snakepit Core]
        L --> Q[Target and Request]
        Q --> X[Executor port]
    end
    subgraph Authority[BEAM execution authority]
        X --> Res[Local authority resolver]
        Res -->|Worker selector| E[Endpoint Service]
        Res -->|Pool selector| P[Pool Service]
        Res -->|Custom selector| S[Custom Service]
        P --> E
        S -->|Endpoint-backed execution| E
        E --> B[Binding port]
    end
    B --> G[Foreign guest]
```

`Target` identifies the logical authority, selector and BEAM placement. The standard local Executor resolves it using an explicit `Runtime.Ref`. The resolved Service handle, local caller PID and resolver options are effect-local. The Binding selects the foreign connection. A direct copied-value invocation requires neither a Pool nor a scope. An application can manage several direct targets without introducing a selection service.

A custom Service obeys the same invocation, ownership and settlement contracts. An Endpoint-backed custom Service cannot bypass Endpoint admission. The local profile uses `Target.node = :local`; remote BEAM resolution belongs to the [distributed execution profile](../future/05-distributed-execution.md).

## 2. Direct invocation and settlement

```mermaid
sequenceDiagram
    participant C as Original caller
    participant R as Bridge Runtime
    participant X as Executor
    participant E as Endpoint
    participant B as Binding
    participant G as Guest
    C->>R: Context, descriptor, args, kwargs
    R->>R: Validate ABI, approvals and Python arguments
    R->>X: Target, Request, local options
    X->>E: Resolve Service and preserve original owner
    E->>E: Validate current fences, capabilities, scope and budget
    alt Final admission rejected before dispatch
        E-->>X: Correlated rejected outcome
        X-->>R: Rejected
    else Admitted
        E->>B: Supervised execute within remaining budget
        B->>G: Authenticated session-fenced request
        G->>G: Authorize, execute, validate terminal and exports
        G-->>B: Terminal response if deliverable
        B-->>E: Correlated outcome or dispatch evidence
        E->>E: Settle physical attempt
        alt Copied result or semantic error
            E-->>X: Completed outcome
            X-->>R: Completed
        else Resource-producing result
            E-->>X: Owner-bound publication
            X-->>R: Forward without proxy confirmation
            R->>E: Original owner confirms receipt
            E-->>R: Confirmed result or publication failure
        else Positive non-dispatch evidence
            E-->>X: Rejected outcome
            X-->>R: Rejected
        else Execution uncertain
            E->>E: Withdraw admission and quarantine incarnation
            E-->>X: Unknown outcome
            X-->>R: Unknown
        end
    end
    R-->>C: One API settlement
```

The neutral request carries request and attempt identities, a positive remaining duration, operation, trace, optional scope and requirements. The operation namespace describes the actual requested capability. A generated descriptor's ABI and environment approval are checked before dispatch; Endpoint independently enforces current suitability and negotiated capability.

Endpoint owns the serial physical admission slot and admitted attempt. A supervised task performs blocking Binding effects outside the Endpoint mailbox. Guest owns semantic admission, execution and resource mutation. A terminal result may be a completed semantic error; it does not imply rollback of effects already performed. Rejection requires positive non-dispatch evidence. Missing or invalid terminal evidence after possible dispatch is unknown.

The resource branch applies when the result creates a scope or exports a live resource, including a copied container with scoped references. Confirmation is performed at the original consumer's API boundary, not by the Executor or an intermediary task. See [resource publication](08_publication_and_recovery.md) for confirmation, abandonment and revocation.

## 3. Admission and workload readiness

```mermaid
flowchart TD
    Start[Configured Endpoint] --> Connect[Authenticated Binding Hello]
    Connect --> Peer{Expected peer and supported profile?}
    Peer -->|no| U[Unavailable]
    Peer -->|yes| Cust{Owned lifecycle?}
    Cust -->|yes| Proof{Current custody and launch proof?}
    Proof -->|no| U
    Proof -->|yes| W{Warmup configured?}
    Cust -->|no| W
    W -->|yes| A[Admit bounded administrative attempt]
    A --> Settled{Warmup settlement}
    Settled -->|Completed successfully| Ready[Workload ready]
    Settled -->|Known failure| U
    Settled -->|Uncertain| Q[Quarantined]
    W -->|no| Ready
    Ready --> Check{Current request admissible?}
    Check -->|yes| Execute[Acquire physical admission and dispatch]
    Check -->|no| Reject[Reject without dispatch]
```

Protocol readiness, workload readiness and physical admission are separate conditions. Warmup is an optional bounded ordinary Operation in an administrative phase, using the same attempt machinery while new workload is refused. It may establish incarnation-owned state; it has no implicit caller scope. If required warmup fails, the Endpoint is unavailable. Unknown warmup execution quarantines the incarnation.

| Admission condition | Required fact |
| --- | --- |
| Authority | Current Endpoint, authority epoch, worker, incarnation and binding/session fence. |
| Lifecycle and transport | Eligible lifecycle, authenticated compatible binding and appropriate readiness for the operation. |
| Owned execution | Current verified custody and launch-bound peer identity. |
| Operation | Supported namespace and applicable capability, trust profile and request bounds. |
| Suitability | Current host `Requirements` and approved fences for workload operations. |
| Owner and scope | Original authorized owner and exact live resource membership when scoped. |
| Capacity and time | Admissible serial execution state and positive remaining budget. |

Final validation and acquisition of the serial slot form one Endpoint admission decision. Selection observations, Pool reservations and a live transport connection cannot grant that slot. Cleanup operations retain their ownership, security, lifecycle and admission checks but are not rejected solely because ordinary deployment suitability changed.

```mermaid
stateDiagram-v2
    [*] --> Unready
    Unready --> ProtocolReady: Compatible verified peer
    ProtocolReady --> WorkloadReady: No warmup or successful warmup
    ProtocolReady --> Unavailable: Known readiness failure
    ProtocolReady --> Quarantined: Uncertain warmup
    WorkloadReady --> Draining: Withdraw new workload
    WorkloadReady --> Unavailable: Idle binding loss
    WorkloadReady --> Quarantined: Unknown execution or failed cleanup
    Draining --> Unavailable: Drain settles or access revoked
    Draining --> Quarantined: Unresolved execution or cleanup
    Unavailable --> ProtocolReady: Authorized safe connection
    Quarantined --> Unready: Verified replacement incarnation
```

The state view summarizes readiness and lifecycle; it is not a second state owner. Current admission (`:available` or `:busy`) is independently observable. A structural eligibility subscription excludes per-call busy transitions. An authorized safe connection requires the applicable lifetime evidence, not merely transport reconnection. Verified replacement is the default after unresolved uncertainty; qualified same-incarnation recovery follows the separate [incarnation contract](08_publication_and_recovery.md).

## 4. Pooled selection and final admission

```mermaid
sequenceDiagram
    participant C as Original caller
    participant P as Pool Service
    participant X as Member Executor
    participant A as Endpoint A
    participant B as Endpoint B
    P->>X: Subscribe to member observations
    X->>A: Establish monitored observation
    X->>B: Establish monitored observation
    A-->>P: Token, source and initial descriptor
    B-->>P: Token, source and initial descriptor
    C->>P: Request and original owner
    P->>P: Enforce queue budget and bounds
    P->>P: Filter, rank and account for selection A
    P->>X: Invoke A with remaining budget
    X->>A: Final atomic admission
    A-->>P: Matching busy rejection with non-dispatch evidence
    P->>P: Release A accounting; evaluate reselection
    alt Safe unscoped reselection permitted
        P->>X: Invoke untried B with same request and attempt IDs
        X->>B: Final atomic admission
        B-->>P: Matching outcome or owner-bound publication
    else Reselection not permitted
        P->>P: Settle without replay
    end
    P-->>C: Outcome or original-owner publication
```

Pool owns bounded ingress, queued jobs, selection, task references and local in-flight reservations. Reservations prevent duplicate accounting within that Pool; they do not grant foreign capacity. The pure Pool Model filters membership and structural eligibility against requirements derived from the Request. `Policy.select/4` ranks the filtered candidates; its result must remain within the eligible set and preserve affinity.

A structural observation is fenced by source, subscription token, authority identity and sequence. Source loss invalidates the cached view. Resubscription establishes a fresh token and baseline; old observations cannot restore eligibility. A custom Executor without observation support may serve basic direct selection without requirements, but missing facts cannot satisfy a requirement. Endpoint independently rechecks the actual operation at admission.

Membership is disjoint across pools by default within the configured topology. Explicit sharing permits contention at the same Endpoint; independent reservations do not provide global fairness or duplicate physical admission.

### Safe reselection

```mermaid
flowchart TD
    R[Candidate outcome] --> Valid{Matching rejected outcome with positive non-dispatch evidence?}
    Valid -->|no| End[Settle without automatic replay]
    Valid -->|yes| Kind{Ordinary unscoped invocation?}
    Kind -->|no| End
    Kind -->|yes| Reason{Recognized routing rejection?}
    Reason -->|no| End
    Reason -->|yes| Time{Live caller and remaining budget?}
    Time -->|no| End
    Time -->|yes| Candidate{Untried eligible member?}
    Candidate -->|no| End
    Candidate -->|yes| Retry[Select alternate with original IDs and remaining budget]
    Retry --> R
```

The reselection reasons are `busy`, `worker_busy`, `draining`, `quarantined`, `target_unavailable` and `session_lost`, when accompanied by positive non-dispatch evidence. Preserve the request and attempt identities, original caller and finite budget; exclude previously tried candidates. Selection is not a new semantic attempt. Scope creation, scoped work, invalid requests, completed outcomes and unknown outcomes are not automatically reselected or replayed.

## 5. Budgets, caller delivery and physical settlement

```mermaid
flowchart TD
    C[Original caller deadline] --> Q[Pool queue if selected]
    Q --> E[Endpoint admission and physical attempt]
    E --> B[Binding execution]
    B --> G[Guest operation]
    C -. remaining duration .-> Q
    Q -. remaining duration .-> E
    E -. remaining duration .-> B
    B -. remaining duration .-> G
    C --> D[Caller delivery boundary]
    E --> S[Physical settlement]
    S --> D
    S --> P[Resource publication if needed]
    P --> D
```

The original finite invocation budget bounds queueing, selection, admission, execution and caller delivery. Each effect owner computes remaining duration using its own monotonic clock and caps subordinate waits by that duration. Absolute monotonic readings do not cross machines. Connection and lease control have their own bounded policies and cannot extend an invocation's original caller deadline.

| Boundary | Deadline or abandonment rule |
| --- | --- |
| Queued, before submission | Pool may remove the job and report positive non-dispatch. |
| Possible submission | Pool cannot infer non-dispatch from task exit or timeout; Endpoint owns physical settlement. |
| Admitted operation | Endpoint settles from valid correlated evidence within the physical attempt boundary; uncertainty withdraws admission. |
| Caller timeout or death | End or abandon caller delivery; no later successful return for that call. |
| Pending resource handoff | Resolve receipt before expiry; unresolved publication retires the affected session. |

The caller receives at most one terminal API response. Late evidence may inform safety and diagnostics but cannot return a second result or revive a revoked resource. Physical completion, caller delivery and cleanup retain independent meanings. An outer timeout cannot cancel arbitrary Python or authorize replay.

## 6. Scope affinity, release and drain

```mermaid
flowchart TD
    Open[Open scope at selected worker A] --> Confirm[Original-owner publication confirmed]
    Confirm --> Scope[Scope identity and owner association]
    Scope --> Work[Scoped invoke, release or close]
    Work --> Route[Resolve original direct or Pool affinity route]
    Route --> E[Endpoint A with original authority and incarnation]
    E --> Check{Current scope, owner and session valid?}
    Check -->|yes| G[Original Guest resource authority]
    Check -->|no| Revoke[Reject stale access or revoke route]
    Ex[Exclude A from new selection] -. preserves affinity .-> Route
    Drain[Drain policy] -. controls admissible operations .-> E
```

A scope is pinned to the original authority/epoch, worker/incarnation, scope ID/generation and owner. Handles add object identity and kind. The local Service validates the active session association and original owner; possession of a token is not permission. A different Pool member, new connection or changed placement label cannot inherit those objects. Guest remains the object authority.

Endpoint owns drain; a successful `drain/2` acknowledges initiation, not cleanup or retirement. Pool exclusion withdraws a member from new unscoped work and scope creation while retaining affinity routes.

| Scope policy | Existing resources | New workload |
| --- | --- | --- |
| `:wait` | Permit existing scoped work and cleanup while draining. | Refuse new unscoped work and scope creation. |
| `:close_scopes` | Settle admitted work, then close existing scopes under the cleanup contract. | Refuse new workload. |
| `:invalidate` | Revoke local access; preserve unresolved execution and cleanup obligations. | Refuse new workload. |

Drain has a finite deadline. Escalation to invalidation does not establish guest cessation or successful finalization. Physical member removal is distinct from exclusion, drain and logical revocation. Owned reclamation requires the [custody contract](09_owned_custody.md); attachment grants no operating-system authority.

## 7. Execution profiles

| Profile | Authority and connection |
| --- | --- |
| Direct attached | Local Endpoint, authenticated Binding, externally managed guest on the same host or a network host. |
| Direct owned | Local Endpoint, Lifecycle and verified local containment with launch-bound peer proof. |
| Pooled | Local Pool selects eligible Endpoint services; attached and owned members retain their own authority boundaries. |
| Custom local | Explicit Executor, Service or Binding implementation preserving the corresponding neutral contracts. |

The gRPC profile uses four unary RPCs, leased sessions and pull cursors. Authentication applies to every RPC; explicit insecure loopback mode is a local development/test profile. A guest network address belongs to Binding configuration, not BEAM authority placement. Alternative language semantics and transport implementations advertise their actual capabilities and preserve admission, correlation, resource affinity and settlement rules.

For the independent future BEAM distribution dimension, see [Distributed execution](../future/05-distributed-execution.md). For framing and negotiation, see [Wire protocol and compatibility](10_wire_and_compatibility.md).

Next: [Runtime ownership and supervision](04_runtime_ownership_and_supervision.md).
