# 05 — Distribution and failure boundaries

[Architecture](../README.md) · [Diagram atlas](README.md) · [Interfaces](../interfaces.md) · [Lifetime contracts](../evolution-contracts.md)

## 1. Authority placement and guest placement

**Current source.** Execution authority, foreign transport and native custody are independent. Remote custody is not remote BEAM execution.

```mermaid
flowchart LR
    subgraph BEAM["Controller BEAM"]
        C["Context and selected executor"] --> E["Worker.Guest"]
        E --> A["Custody adapter"]
    end
    A -->|Linked| L["Local Sub session and guardian"]
    A -->|Local Independent| I["SubInd.Local (sub_ind) IPC and guardian"]
    A -->|Remote Independent| R["SubIndRemote (sub_ind_remote) with SSL"]
    R -->|authenticated custody protocol| AG["Native agent on target host"]
    AG --> G3["Target guardian and guest"]
    L --> G1["Local guest"]
    I --> G2["Local independent guest"]
```

A pinned route contains a portable Target and effect-local executor options. `Target.node = :local` does not identify the foreign host. The agent address, credentials and approved profile are deployment/custody configuration. For named local services only, an explicit `Runtime.Ref` resolves the Registry. Future attached gRPC has a separate operator-owned lifecycle and is outside active QC.

| Dimension | Current serial source | Separate or future profile |
| --- | --- | --- |
| BEAM execution authority | Local pinned Guest; optional explicit fixed-member selection | Named Runtime / attached Endpoint; future authenticated remote authority |
| Guest transport | PG2 over stdio; optional local IPC | Future attached gRPC protocol 1, compatible externally supplied server; additional negotiated carriers |
| Guest custody | Sub Linked or SubInd local/remote | Attached external ownership; alternative verified providers and future custody transfer |
| Work acceptance | Bounded synchronous invocation and scoped resources | Separate copied-value Jobs implementation; future durable semantic jobs and distributed work |

```mermaid
flowchart TD
    A["Attempt"] --> B{Positive non-dispatch?}
    B -->|yes| R["Rejected"]
    B -->|no or uncertain| T{Matching valid terminal evidence?}
    T -->|yes| C["Completed; assess value / error"]
    T -->|no| U["Unknown; never replay automatically"]
    C --> S["Separate session reuse / publication decision"]
    U --> S
    R --> S
    S --> K{Original custody cleanup confirmed?}
    K -->|yes| F["Retire original obligation"]
    K -->|no| H["Retain uncertainty and capacity debt as applicable"]
```

The outcome is not a custody receipt. A known completed call remains completed when its delivery or later cleanup fails. Independent recovery can re-establish management authority for the original domain but cannot reconstruct an interrupted result. See [current baseline](../current-state.md).

**Extended failure and distribution design.** Sections 2–7 preserve portable identity, attached Binding loss and the future multi-BEAM authority protocol. Where those diagrams show a leased gRPC Binding, they refer to the future standalone attached gRPC profile, not the active linked stdio runtime or active neutral Endpoint contracts.

## 2. Identity, authority and correlation

```mermaid
flowchart TD
    A["Logical authority and epoch"] --> W["Worker and incarnation"]
    W --> S["Current binding and leased session"]
    S --> I["Request and attempt correlation"]
    S --> R["Scope and generation"]
    O["Original authorized owner"] --> R
    R --> H["Handle identity and kind"]
    I --> P["Resource publication correlation"]
    O --> P
    R --> P
    T["Trace and spans"] -. diagnostic causality .-> I
    V["Observation token and sequence"] -. advisory identity .-> W
```

| Identity | Contract |
| --- | --- |
| Authority ID and epoch | Logical execution authority and current routing/admission generation. An epoch fences old routes; it is not recovery evidence. |
| Worker ID and incarnation | Logical endpoint and actual foreign execution incarnation. Replacement requires positive evidence of a different incarnation. |
| Binding reference and session ID | Local event source and current foreign lease. The local reference is never a portable token. |
| Request and attempt IDs | Logical operation and semantic attempt. Preserved across forwarding and safe candidate reselection. |
| Selection identity | Routing decision distinct from semantic execution; cannot grant admission. |
| Scope and handle | Original authority and epoch, domain and epoch, owner, scope/generation and object identity; exact affinity and membership required. |
| Publication correlation | Original operation, owner, scope/export and session association, established before exposing the result. |
| Observation token and sequence | Fenced advisory source and ordering within its epoch; not a physical reservation. |
| Trace and span IDs | Diagnostic causality, independent of authorization and retry identity. |
| Generation ID and ABI | Generated artifact identity and semantic descriptor compatibility. |

Portable identifiers are bounded data. Local PIDs, monitors, task and subscription references, service handles, `Runtime.Ref`, publication closures, credential paths and absolute monotonic readings remain within the effect shell. Scope and handle identity alone is not authorization. Neither operation correlation nor trace identity is an implicit replay or deduplication key.

## 3. Execution outcome and caller observation

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Rejected: Positive evidence of no dispatch
    Pending --> PossibleDispatch: Submission may occur
    PossibleDispatch --> Rejected: Correlated positive non-dispatch evidence
    PossibleDispatch --> Completed: Matching validated completed terminal
    PossibleDispatch --> Unknown: Uncertain effect or invalid terminal
    Rejected --> [*]
    Completed --> [*]
    Unknown --> [*]
```

| Outcome | Meaning | Automatic reselection |
| --- | --- | --- |
| `rejected` | Positive evidence that the operation was not dispatched/effected according to its contract. | Only the bounded, recognized unscoped cases in [Execution paths](03_execution_paths.md). |
| `completed` | A matching validated terminal result, including a semantic exception. | Never. |
| `unknown` | No valid terminal or non-dispatch proof at the settling boundary. | Never. |

The pure Attempt reducer makes settlement decisions from correlated evidence; Endpoint interprets effects and owns the physical attempt. A terminal outcome is not permission for future admission. A completed exception does not reverse prior effects. Unknown does not assert either success or cessation.

```mermaid
flowchart TD
    E["Guest or transport evidence"] --> S["Endpoint physical settlement"]
    S --> V["Execution outcome"]
    S --> R{Committed resource result?}
    R -->|yes| P["Original-owner publication"]
    R -->|no| D["Ordinary caller delivery"]
    P -->|Confirmed| D
    P -->|Unresolved| Q["Retire affected session"]
    C["Caller deadline or abandonment"] -. bounds .-> D
    C -. bounds .-> P
    Q --> F["Revoke resource usability"]
    F --> K["Logical cleanup or custody resolution"]
```

Physical settlement, publication, caller delivery and cleanup are separate facts. A caller can receive unknown delivery while Endpoint has a completed physical outcome. A known result cannot become positive non-dispatch because an intermediary lost it. A caller deadline, dead task or lost reply never proves execution stopped. A late matching terminal may establish safety-relevant facts without changing a settled caller response. No revoked scope or handle is revived by late evidence.

## 4. Binding and session loss

The session-bearing Binding supplies a current event-source reference and negotiated fence. Endpoint accepts loss evidence only from the current source and expected worker/incarnation/session; it also monitors source death. A valid matching peer session-loss rejection enters the same withdrawal path. Stale events cannot invalidate a newer binding or establish a clean handoff.

```mermaid
sequenceDiagram
    participant E as Endpoint
    participant B as Binding / Session
    participant G as Guest lease and execution
    E->>B: Execute current fenced request
    B->>G: Authenticated Invoke
    Note over G: Foreign execution may continue independently
    B-->>E: Current fenced loss evidence
    E->>E: Withdraw eligibility and revoke old routes
    alt Correlated completed terminal established
        E->>E: Preserve physical completion
        E->>E: Resolve or abandon caller delivery
    else Positive non-dispatch established
        E->>E: Preserve rejected settlement
    else No valid settlement evidence
        E->>E: Settle unknown and quarantine incarnation
    end
    E->>E: Retain unresolved publication and cleanup obligations
    Note over E,G: Connection loss is not cessation or cleanup proof
```

The wire frame and body identities remain distinct: `Frame.protocol` identifies the protobuf envelope; the negotiated body carries the session and operation fences. The local binding event is not a new RPC or protobuf field. A session-bearing transport can abandon a connection and cease renewal without advertising a clean Close.

Idle loss withdraws readiness and revokes session-bound routes. Active loss additionally requires physical settlement of the admitted attempt. If execution, resource publication or cleanup is unresolved, the incarnation is unsafe. The guest may still be executing or cleaning resources; neither the absence of a socket nor lease expiry proves otherwise. Guest safety state persists across a new host epoch or connection.

### Reconnection and readmission

```mermaid
flowchart TD
    Loss["Binding loss or withdrawn authority"] --> Revoke["Withdraw admission and revoke affected routes"]
    Revoke --> Resolve{Positive clean handoff established?}
    Resolve -->|yes| Claim["Authorize fresh session and route epoch"]
    Resolve -->|no| Hold["Retain unsafe or unresolved obligations"]
    Hold --> Replacement{Verified different incarnation?}
    Replacement -->|yes| Claim
    Replacement -->|no| Recover{Qualified positive recovery established?}
    Recover -->|no| Block["Unavailable or quarantined"]
    Recover -->|yes| Claim
    Claim --> Cust{Owned Endpoint?}
    Cust -->|yes| Check{Current custody and launch-bound peer proof?}
    Check -->|no| Block
    Check -->|yes| Ready["Negotiate, evaluate readiness and warmup"]
    Cust -->|no| Ready
```

After unresolved uncertainty, verified replacement is the default. Same-incarnation recovery requires the full positive evidence specified in [Publication and recovery](08_publication_and_recovery.md), including fencing, quiescence, resolved resource/activity obligations and authorization. A new lease or authority epoch cannot by itself satisfy that contract. Clean voluntary handoff is distinct from recovery after an unsafe event. Old scope tokens remain revoked in either case.

An attached Endpoint can withdraw its session and local access, but cannot claim foreign process destruction. An owned Endpoint requires the Lifecycle's exclusive custody and actual containment evidence. Authorized reclamation and positive absence precede replacement of unresolved owned containment. See [Owned containment and durable custody](09_owned_custody.md).

## 5. Failure domains and obligations

```mermaid
flowchart LR
    C["Caller and delivery"] --> P["Pool queue and selection"]
    P --> E["Endpoint admission and settlement"]
    E --> B["Binding and session"]
    B --> G["Guest execution and heap"]
    E -. owned authority .-> L["Lifecycle"]
    L --> M["Containment provider"]
    L --> S["Durable custody store"]
```

Each domain owns its own state and evidence. Loss of an upstream process does not prove that downstream effects ceased. Loss of a transport does not establish guest cleanup. Loss of a custody process does not remove a durable launch obligation.

| Failure or event | Required response | Boundary of the evidence |
| --- | --- | --- |
| Target resolution fails before dispatch | Reject if non-dispatch is established. | No effect through that route; no inference about an unrelated guest. |
| Readiness or admission rejects a request | Return matching rejection. | No dispatch for that request; selection is not a reservation. |
| Pool queue deadline before submission | Remove the job and settle rejection. | No submitted attempt for that job. |
| Pool loses task after possible submission | Abandon caller delivery or settle unknown as appropriate; Endpoint retains physical authority. | Task death does not stop foreign work. |
| Caller dies or deadline expires | End caller delivery; resolve owner cleanup and pending resource publication. | No inferred foreign cancellation. |
| Idle binding/session loss | Withdraw readiness and revoke local routes. | No proof of guest cleanup or safe handoff. |
| Active binding/session loss | Correlate physical evidence; quarantine unresolved execution. | No inferred cessation, replay permission or rollback. |
| Malformed or mismatched terminal after possible dispatch | Refuse the result; settle unknown absent valid evidence. | No proof of non-dispatch. |
| Completed semantic exception | Preserve completed error and applicable cleanup obligations. | Previous effects are not undone. |
| Cursor advancement followed by export/encoding failure | Invalidate cursor and return bounded completed error if deliverable. | Consumed item is not replayable; cleanup is separate. |
| Owner-bound publication unresolved | Retire affected session, revoke routes and preserve known settlement. | A committed export or proxy receipt is not owner delivery. |
| Finalizer fails or cleanup remains unknown | Preserve unresolved obligation; quarantine where required. | No automatic arbitrary finalizer replay or successful cleanup claim. |
| Endpoint or BEAM authority restarts | Fence old routes and establish authorized readmission. Reconcile owned stores. | Restart does not reset guest incarnation safety. |
| Owned launch reply lost | Resolve original durable intent and actual containment under valid authority. | No positive absence or permission to duplicate launch. |
| Custody authority lost | Withdraw admission; retain unresolved record. | No unilateral reclamation or transfer permission. |
| Positive physical reclamation | Resolve physical custody under the record contract. | Destruction does not establish logical finalizer success or reversal of external effects. |

The caller-facing error, physical attempt status, local eligibility, unresolved cleanup diagnostics and custody status may differ without contradiction. Diagnostics are bounded projections of the authoritative state, not an independent state owner or remote heap census.

## 6. Negotiated compatibility

```mermaid
flowchart TD
    Peer["Authenticated peer"] --> Envelope{Supported frame protocol?}
    Envelope -->|yes| Body{Supported body and fence contract?}
    Body -->|yes| Caps{Capability schema and required guarantees?}
    Caps -->|yes| Session["Authorized session and limits"]
    Session --> Ready["Endpoint readiness and admission"]
    Desc["Installed definition ABI"] --> Host["Host semantic and generation checks"]
    Host --> Ready
    Envelope -->|no| Deny["Reject without execution"]
    Body -->|no| Deny
    Caps -->|no| Deny
```

Envelope, body, capabilities, operation namespaces, native Python descriptor ABI, artifact approval and persistent custody formats are independently identified contracts. Protobuf schema compatibility does not establish body or Python semantic compatibility. Authenticated negotiation establishes a supported combination before readiness. Each operation is still subject to its namespace, trust, bounds, scope and capability checks.

The proposed unified guest gRPC profile requires PG2 framing; the future standalone attached extension uses its separate protocol-1 JSON envelope and does not ship a Bridge server. The serial PG2 hello validates the required serial capability set. `snakepit.future/1` capability data belongs to the broader attached/future design; it is not evidence of implemented concurrent or streaming lanes. Python operation namespace `snakebridge.python/2` and descriptor ABI 2 identify separate semantic boundaries. Compatible product releases may share these contracts. Unsupported profiles are rejected; a later negotiated combination must preserve closed authority-bearing shapes, value domains, correlation and bounded limits. Persistent records retain their original identity under compatible readers. See [Wire protocol and compatibility](10_wire_and_compatibility.md) and [Interfaces](../interfaces.md).

## 7. Future distributed BEAM authority

```mermaid
flowchart TD
    subgraph A["BEAM A: caller authority"]
        C["Application or Bridge Runtime"] --> X["Placement-aware Executor"]
        X --> O["Caller-side owner-session adapter"]
    end
    subgraph B["BEAM B: execution authority"]
        I["Authenticated remote Service ingress"] --> R["Local Service resolution"]
        R -->|Direct| E["Endpoint"]
        R -->|Pool| P["Local Pool"]
        P --> E
        E --> T["Binding"]
    end
    O <-->|Versioned inter-BEAM owner protocol| I
    T <-->|Foreign guest protocol| G["Guest"]
```

The distributed synchronous profile extends the effectful Executor resolution and Service ingress across BEAM nodes. Core data, Attempt settlement, scope identity and the Binding contract retain their meaning. The remote authority resolves its own local Service, associates an authenticated remote owner session with the original caller, and admits the operation at the owning Endpoint. Process-local values and confirmation closures never cross the node boundary. Guest transport and Python ABI remain independent of this inter-BEAM protocol.

Distributed observations are advisory; physical capacity remains exclusively with the owning Endpoint. A partition, node-down notification or new routing epoch cannot establish exclusive authority transfer, cessation or safe reuse of an incarnation. Without positive evidence, authority transfer fails closed. Resource tokens retain original affinity; remote publication requires original-owner delivery resolution, not ingress acknowledgment. Durable job acceptance, persistence and recovery form a separate profile rather than a change to synchronous Outcome semantics.

The complete remote ownership, forwarding, deadline, publication, partition, transfer and durability contracts are specified in [Distributed Snakepit execution](../future/05-distributed-execution.md). The [functional core and effect boundaries](12_functional_core.md) define the stable ports used by that profile.

Next: [Configuration, environments and generation](06_configuration_environment_and_generation.md).

## Foundation refinement

The operation reference travels as data, not authority. Resource domains and transport worker fences are independent. See [foundations](../20261219/foundations.md).
