# 03 — Execution paths

[Architecture](../README.md) · [Diagram atlas](README.md) · [Interfaces](../interfaces.md) · [Architecture contracts](../decisions.md)

## Current source — actual generated Direct call

```mermaid
sequenceDiagram
    participant C as Original caller / Task
    participant B as Bridge Runtime (caller)
    participant E as Worker.Guest
    participant S as Selected custody adapter / Sub
    participant F as Foreign guest
    C->>B: Generated call with Context and input, e.g. decompress(ctx, bytes)
    B->>B: Semantic validation, fresh request/attempt/trace
    B->>B: Try explicit executor one-cell Inbox admission
    alt Slot unavailable or caller-side validation fails
        B-->>C: Rejected before posting work
    else Admitted
        B->>E: Post admitted request
        E->>E: Resolve installed catalog, validate and lower
        E->>S: Bounded async writes and reads (PG2)
        S->>F: Complete framed invocation
        F-->>S: Correlated terminal bytes
        S-->>E: Read/receipt evidence
        E->>E: Assess and settle in reducer
        alt Live resource publication
            E-->>C: Owner-bound Publication
            C->>E: Confirm original token
        end
        E-->>C: Correlated receipt / return signal
        B-->>C: Project value/error or full outcome
    end
```

`Worker.Guest` is the actual executor returned by `Snakepit.Direct.context/1`; no Service resolution hop or attached `Worker.Endpoint` is required. Its shell interprets bounded reducer effects and calls the selected adapter within the Guest process. Stdio uses asynchronous Sub I/O, independent stderr, write receipts and contiguous ACKs. The optional local helper transports the same complete guest frames. Caller loss, deadline or uncertain terminal can retire the endpoint; physical cleanup is separately observed. A copied terminal already validated remains completed even if subsequent transport/cleanup fails. Independent acquisition and leases are additional effects, not a different generated call contract. The remaining invocation budget plus reserve must fit strictly inside one conservative joint grant. Refresh, when possible, occupies the same lane and rechecks the original hard lifetime; a guest pre-commit lease check is not an atomic commit deadline.

```mermaid
flowchart LR
    H["Host starts ready endpoints"] --> A["Guest A / gate"]
    H --> B["Guest B / gate"]
    H --> P["Pool coordinator with fixed member descriptors"]
    C["Caller with pooled context"] -->|checkout| P
    P -->|one-shot reservation| A
    P -->|or reservation| B
    P -->|grant to original caller| C
    C -->|submit directly to granted member| A
    C -. or selected member .-> B
```

This is the explicit source consumer, not automatic `pool: true` provisioning. Pool does not own the endpoints, resource handles or native lifetimes. Each member arbitrates pinned and pooled admission at the same gate. Stopping the pool does not stop the members. See Bridge `integration/contracts/full.exs`.

---

**Extended execution design.** Sections 1–7 retain the generalized Service/Endpoint, requirements, selection, warmup, managed drain and future profile contracts. They describe the intended abstraction and the separate attached/generic Endpoint path, not additional hops in the current Guest call.

## 1. Invocation and target resolution

Snakepit provides a single neutral execution contract for direct, pooled and custom services. SnakeBridge submits bounded semantic data for generated calls. Explicit dynamic profiles carry direct operations. Service selection is independent of Python semantics, guest network placement and operating-system custody.

```mermaid
flowchart TD
    subgraph Bridge["SnakeBridge"]
        F["Dynamic call or generated binding"] --> R["Context and Runtime"]
        R --> L["Validate semantic input or explicit direct operation"]
    end
    subgraph Core["Snakepit Core"]
        Q["Portable Target and Request"]
        X["Executor contract"]
        Svc["Service contract"]
        Bind["Binding contract"]
    end
    subgraph Authority["Local BEAM execution authority"]
        LX["Configured Executor implementation"] --> Res["Local authority resolver"]
        Res -->|Worker| E["Endpoint Service"]
        Res -->|Pool| P["Pool Service"]
        Res -->|Custom| S["Custom Service"]
        P --> E
        S -->|Endpoint-backed execution| E
        E --> D["Host definition, principal and grant"]
        D --> B["Binding implementation"]
    end
    L --> Q
    Q --> LX
    X -.-> LX
    Svc -.-> E
    Svc -.-> P
    Svc -.-> S
    Bind -.-> B
    B --> G["Foreign guest"]
```

`Target` identifies the logical authority, selector and BEAM placement. The standard local Executor resolves it using an explicit `Runtime.Ref`. The resolved Service handle, local caller PID and resolver options are effect-local. The Binding selects the foreign connection. A direct copied-value invocation requires neither a Pool nor a scope. An application can manage several direct targets without introducing a selection service.

A custom Service obeys the same invocation, ownership and settlement contracts. An Endpoint-backed custom Service cannot bypass Endpoint admission. The local profile uses `Target.node = :local`; remote BEAM resolution belongs to the [distributed execution profile](../future/05-distributed-execution.md). Core defines the portable data and port contracts; service resolution, admission, supervision and I/O belong to their effectful implementations. Dashed edges identify contract implementations, not execution hops.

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
    Note over C,R: Runtime executes at the original caller boundary
    R->>R: Validate ABI, approvals and Python arguments
    alt Local validation fails
        R-->>C: Local rejection without dispatch
    else Valid neutral request
        R->>X: Target, Request, local options
        X->>X: Resolve Service and original owner
        alt No valid route and positive non-dispatch
            X-->>R: Correlated rejection
        else Current Service resolved
            X->>E: Invoke with remaining budget and original owner
            E->>E: Validate fences, capability, scope and admission
            alt Admission rejected before dispatch
                E-->>X: Correlated rejection
            else Admitted
                E->>B: Supervised execute with remaining budget
                alt Positive non-dispatch established
                    B-->>E: Correlated rejection evidence
                else Possible guest submission
                    B->>G: Session-fenced invocation
                    G->>G: Authorize and execute if admitted
                    alt Matching terminal response available
                        G-->>B: Terminal result after validation
                        B-->>E: Validated correlated outcome
                    else Terminal response unavailable or invalid
                        B-->>E: Uncertainty or local attempt deadline
                    end
                end
                E->>E: Settle physical attempt from correlated evidence
                alt Known completed result with resource exports
                    E->>E: Establish pending owner-bound publication
                    E-->>X: Local Publication envelope
                else No resource publication required
                    Note over E: Unknown execution withdraws admission and quarantines
                    E-->>X: Completed, rejected or unknown outcome
                end
            end
            X-->>R: Forward result without proxy confirmation
        end
        alt Caller still within delivery boundary
            alt Pending resource publication
                R->>E: Confirm in original owner context
                alt Handoff positively resolved before deadline
                    E-->>R: Confirmation
                    R-->>C: Usable resource result
                else Handoff unresolved
                    Note over E: Revoke routes and retire session
                    R-->>C: Publication failure if caller still waiting
                end
            else Ordinary outcome
                R-->>C: One terminal API outcome
            end
        else Caller delivery abandoned or expired
            Note over C,E: No later successful delivery. Resolve pending exports or retire session.
        end
    end
```

The neutral request carries request and attempt identities, a positive remaining duration, operation, trace, optional scope and requirements. Selection uses exact pair membership for generated calls and the concrete namespace for direct operations. Endpoint resolves the installed definition and independently checks the resulting namespace, current principal, grant and suitability.

Endpoint owns the serial physical admission slot and admitted attempt. A supervised task performs blocking Binding effects outside the Endpoint mailbox. Guest owns semantic admission, execution and resource mutation. A terminal result may be a completed semantic error; it does not imply rollback of effects already performed. Rejection requires positive non-dispatch evidence. Missing or invalid terminal evidence after possible dispatch is unknown. An Endpoint can settle from a local deadline or failure event without receiving a Binding reply.

The resource path applies to scope creation or an export of a live resource, including references nested inside copied containers. Guest export commit and Endpoint physical settlement are necessary but do not establish caller receipt. The original consumer resolves the effect-local publication before returning a usable result. Neither Executor nor an intermediary task can confirm on the consumer's behalf. In the sequence, Runtime denotes code executing in the original caller's context, not a separate resource owner.

Caller delivery is independently bounded. An expired or abandoned call receives no later successful result. If physical completion is established but resource delivery is unresolved, retain the completion fact and retire the affected session. See [resource publication](08_publication_and_recovery.md) for confirmation, abandonment and revocation.

## 3. Admission and workload readiness

```mermaid
flowchart TD
    Start["Configured Endpoint"] --> Connect["Authenticated Binding Hello"]
    Connect --> Peer{"Expected peer and supported profile?"}
    Peer -->|No| U["Unavailable"]
    Peer -->|Yes| Safe{"Current incarnation authorized for admission?"}
    Safe -->|Unresolved uncertainty| Q["Quarantined"]
    Safe -->|Other failure| U
    Safe -->|Yes| Cust{"Owned lifecycle?"}
    Cust -->|Yes| Proof{"Current custody and launch proof?"}
    Proof -->|No| U
    Proof -->|Yes| Proto["Protocol ready"]
    Cust -->|No| Proto
    Proto --> W{"Warmup configured?"}
    W -->|Yes| A["Admit bounded administrative attempt"]
    A --> Settled{"Warmup settlement"}
    Settled -->|Completed successfully| Ready["Workload ready"]
    Settled -->|Known failure| U
    Settled -->|Uncertain| Q
    W -->|No| Ready
    Ready --> Check{"Final atomic request admission"}
    Check -->|Admitted| Execute["Acquire serial slot and dispatch"]
    Check -->|Rejected| Reject["Reject without dispatch"]
```

Protocol readiness, workload readiness and physical admission are separate conditions. Warmup is an optional bounded ordinary Operation in an administrative phase, using the same attempt machinery while new workload is refused. It may establish incarnation-owned state; it has no implicit caller scope. If required warmup fails, the Endpoint is unavailable. Unknown warmup execution quarantines the incarnation.

| Admission condition | Required fact |
| --- | --- |
| Authority | Current Endpoint, authority epoch, worker, incarnation and binding/session fence. |
| Lifecycle and transport | Eligible lifecycle, authenticated compatible binding and appropriate readiness for the operation. |
| Owned execution | Current verified custody and launch-bound peer identity. |
| Operation | Supported namespace and applicable capability, trust profile and request bounds. |
| Suitability and contract | Advisory `Requirements` matching plus `Core.Admission.check/5` over current authority, trusted deployment `Evidence` (an approved pair-to-binding map and `:embedded`/`:external` isolation) and explicit host `Grant`. |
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
    WorkloadReady --> Unavailable: Idle binding loss without known uncertainty
    WorkloadReady --> Quarantined: Unknown execution or unresolved publication or cleanup
    Draining --> Unavailable: Drain completes without unresolved uncertainty
    Draining --> Quarantined: Unresolved execution or publication or cleanup
    Unavailable --> Quarantined: Incarnation uncertainty established
    Unavailable --> Unready: Safe reconnection or replacement authorized
    Quarantined --> Unready: Verified replacement incarnation
```

The state view summarizes readiness and lifecycle; it is not a second state owner. Current admission (`:available` or `:busy`) is independently observable. A structural eligibility subscription excludes per-call busy transitions. Unavailable is not permission to reconnect and admit; it describes withdrawn eligibility. A new handshake requires the applicable lifetime evidence and must not erase known incarnation uncertainty. Verified replacement is the default after unresolved uncertainty; qualified same-incarnation recovery follows the separate [incarnation contract](08_publication_and_recovery.md).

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
    A-->>X: Token, source and initial descriptor
    X-->>P: Initial observation A
    X->>B: Establish monitored observation
    B-->>X: Token, source and initial descriptor
    X-->>P: Initial observation B
    C->>P: Request and original owner
    alt Queue admission rejected or expires before submission
        P-->>C: Rejected if caller still waiting
    else Eligible candidate A selected
        P->>P: Account for selection A
        P->>X: Invoke A with original IDs and remaining budget
        X->>A: Final atomic admission
        alt Matching outcome or publication returned
            A-->>X: Correlated result
            X-->>P: Forward result
        else Delivery path fails after possible submission
            Note over P,A: No inferred non-dispatch or physical cessation
            P->>P: Settle local delivery as unknown
        end
        alt Safe unscoped reselection permitted
            P->>P: Release A accounting and select untried B
            P->>X: Invoke B with same IDs and remaining budget
            X->>B: Final atomic admission
            alt Matching outcome or publication returned
                B-->>X: Correlated result
                X-->>P: Forward result
            else Delivery path fails after possible submission
                P->>P: Settle local delivery as unknown
            end
        else First result terminal or no safe alternate
            Note over P: Do not replay
        end
        P->>P: Settle local job accounting
        alt Caller still within delivery boundary
            alt Ordinary outcome
                P-->>C: Terminal outcome
            else Resource publication
                P-->>C: Forward pending publication without confirmation
                Note over C,B: Original caller confirms with the selected owning Endpoint
            end
        else Delivery abandoned or expired
            Note over P,B: Resolve publication and preserve Endpoint settlement
        end
    end
```

Pool owns bounded ingress, queued jobs, selection, task references and local in-flight reservations. Reservations account for selected or active work within that Pool; they do not grant physical capacity. The Pool settles its own queue and delivery obligations even if the Endpoint's physical outcome cannot be observed. It forwards any resource publication to the original consumer; it neither acknowledges the export itself nor reassigns the resource to another member. The pure Pool Model filters membership and structural eligibility against requirements derived from the Request. `Policy.select/4` ranks the filtered candidates; its result must remain within the eligible set and preserve affinity.

A structural observation is fenced by source, subscription token, authority identity and sequence. Source loss invalidates the cached view. Resubscription establishes a fresh token and baseline; old observations cannot restore eligibility. An Executor without observation support may support basic selection without requirements; it cannot claim missing suitability facts. Observation loss does not establish that an active attempt stopped. Endpoint independently rechecks the actual operation at admission.

Membership is disjoint across pools by default within the configured topology. Explicit sharing permits contention at the same Endpoint; independent reservations do not provide global fairness or duplicate physical admission.

### Safe reselection

```mermaid
flowchart TD
    R["Candidate outcome"] --> Valid{"Matching rejection with positive non-dispatch evidence?"}
    Valid -->|No| Stop["Settle without automatic replay"]
    Valid -->|Yes| Kind{"Ordinary unscoped invocation?"}
    Kind -->|No| Stop
    Kind -->|Yes| Reason{"Recognized routing rejection?"}
    Reason -->|No| Stop
    Reason -->|Yes| Time{"Live caller and remaining budget?"}
    Time -->|No| Stop
    Time -->|Yes| Candidate{"Untried eligible member?"}
    Candidate -->|No| Stop
    Candidate -->|Yes| Retry["Invoke alternate with original IDs and remaining budget"]
    Retry --> R
```

The reselection reasons specified by the local architecture contract are `busy`, `worker_busy`, `draining`, `quarantined`, `target_unavailable` and `session_lost`, when accompanied by positive non-dispatch evidence. Preserve the request and attempt identities, original caller and finite budget; exclude previously tried candidates. Selection is not a new semantic attempt. Scope creation, scoped work, invalid requests, completed outcomes and unknown outcomes are not automatically reselected or replayed. If a candidate never returns a valid matching result after possible submission, its absence is not a rejection and does not satisfy the reselection predicate. The loop is bounded by the untried eligible set and the original budget.

## 5. Budgets, caller delivery and physical settlement

```mermaid
flowchart TD
    C["Original call and finite deadline"] --> X["Resolve target"]
    X -->|Direct or custom| E["Endpoint admission"]
    X -->|Pooled| Q["Bounded queue and selection"]
    Q --> E
    X -->|Proven resolution rejection| D
    Q -->|Proven pre-submission rejection| D
    E -->|Admitted| B["Binding execution"]
    B --> G["Guest operation"]
    G -. terminal evidence if available .-> S["Endpoint physical settlement"]
    B -. dispatch evidence or failure .-> S
    E -->|Rejected before dispatch| S
    E -. local failure or deadline .-> S
    S --> Kind{"Resource-producing completion?"}
    Kind -->|No| D["Caller delivery gate"]
    Kind -->|Yes| P["Resolve owner-bound publication"]
    P -->|Resolved| D
    P -->|Unresolved| Retire["Revoke routes and retire session"]
    Retire --> D
    C -. original deadline and owner lifetime .-> D
    C -. original deadline bounds publication .-> P
    D --> Gate{"Live caller within original delivery boundary?"}
    Gate -->|Yes| Result["One terminal result: outcome or publication failure"]
    Gate -->|No| Abandoned["No later successful delivery"]
```

The original finite invocation budget bounds target resolution, queueing, selection, admission, execution and caller delivery. The flowchart separates submission and physical settlement from the independently bounded caller delivery gate. A pre-dispatch failure in resolution or queueing can settle locally without acquiring an Endpoint admission slot. Each effect owner computes remaining duration using its own monotonic clock and caps subordinate waits by that duration. Absolute monotonic readings do not cross machines. Connection and lease control have their own bounded policies and cannot extend an invocation's original caller deadline. A remaining duration is a bound on the receiving effect, not proof of synchronized clocks, remote expiry or physical cessation.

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
    Open["Open scope at selected worker A"] --> Confirm{"Original-owner publication resolved?"}
    Confirm -->|No or uncertain| Fail["No usable scope. Retire session if publication remains unresolved."]
    Confirm -->|Yes| Scope["Scope identity and owner association"]
    Scope --> Work["Scoped invoke, release or close"]
    Work --> Route["Resolve original direct or Pool affinity route"]
    Route --> E["Endpoint A with original authority and incarnation"]
    E --> Check{"Current scope, owner, session and admission valid?"}
    Check -->|Yes| G["Original Guest resource authority"]
    Check -->|No| Reject["Reject operation without dispatch"]
    Ex["Exclude A from new selection"] -. preserve affinity .-> Route
    Drain["Drain policy"] -. restrict admissible operations .-> E
    Loss["Session loss or scope invalidation"] --> Revoke["Fence affected local routes"]
    Revoke --> Cleanup["Resolve cleanup and custody independently"]
```

A scope is pinned to the original authority/epoch, domain ID/epoch, scope ID/generation and owner; this worker profile maps the actual worker/incarnation to that domain. Handles add object identity and kind. The local Service validates the active session association and original owner; possession of a token is not permission. A different Pool member, new connection or changed placement label cannot inherit those objects. Guest remains the object authority. An unauthorized or stale operation is rejected; a request from the wrong owner does not itself authorize revocation of another owner's valid resource. Session loss and explicit invalidation fence the affected routes under their own authority.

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

The future standalone gRPC profile uses four unary RPCs, leased sessions and pull cursors. Authentication applies to every RPC; explicit insecure loopback mode is a local development/test profile. A guest network address belongs to Binding configuration, not BEAM authority placement. Alternative language semantics and transport implementations advertise their actual capabilities and preserve admission, correlation, resource affinity and settlement rules.

For the independent future BEAM distribution dimension, see [Distributed execution](../future/05-distributed-execution.md). For framing and negotiation, see [Wire protocol and compatibility](10_wire_and_compatibility.md).

Next: [Runtime ownership and supervision](04_runtime_ownership_and_supervision.md).

## Foundation refinement

Endpoint owns final admission only in the worker profile. The selected non-worker backend owns its own admission. Exact-request grants are host-local. See [foundations](../20261219/foundations.md).
