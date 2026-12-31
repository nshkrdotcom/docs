# 08 — Resource publication and incarnation recovery

[Diagram atlas](README.md) · [Architecture](../README.md) · [Lifetime contracts](../evolution-contracts.md) · [Interfaces](../interfaces.md)

## Current source — publication and retirement in the serial Guest

```mermaid
sequenceDiagram
    participant C as Original caller
    participant E as Worker.Guest / State
    participant F as Foreign guest
    participant S as Selected custody adapter
    C->>E: Scoped request and original owner
    E->>F: Authorized correlated invocation
    F-->>E: Terminal value / exported handle
    E->>E: Validate receipt and owner / domain fence
    alt Publish live resource
        E-->>C: Worker.Publication token (local only)
        C->>E: Confirm token before deadline
        E-->>C: Usable result after confirmation
    else Copied result or foreign error
        E-->>C: Correlated outcome
    end
    opt Publication or session unresolved
        E->>E: Withdraw admission and invalidate routes
        E->>S: Stop and observe original custody
        S-->>E: Confirmed or unresolved cleanup evidence
    end
```

Guest owns the serial lane and local scope/owner association. The remote semantic table owns foreign resources. `Snakepit.Worker.Publication` binds the original local owner, endpoint, token and deadline; it is not a guest RPC or durable job receipt. The reducer settles correlated terminal evidence independently from delivery and cleanup. Linked does not recover across VM loss; Independent reclaims the original domain for management, not live scope/handle migration. A scope-owner death retires the current serial Guest. Neither a timeout nor lease expiry proves physical cessation.

**Extended publication and recovery design.** The generalized Endpoint, multiple resources, clean handoff and future recovery cases below are retained as target contracts. The current generated profile must not claim the richer reuse/resumption behaviors merely because the data types exist.

## 1. Authority and lifetime model

A resource-producing invocation spans execution, export, publication and cleanup. Each has its own authority and terminal facts. The Endpoint coordinates host-side admission, settlement and resource routes; the Guest owns foreign objects and managed activity. Pool schedules and forwards calls without acquiring either authority.

| Concern | Authority | Facts |
| --- | --- | --- |
| Physical invocation settlement | Endpoint, using correlated Binding and Guest evidence | Rejected, completed (value or semantic error), unknown. |
| Foreign export transaction | Guest | Staged objects, committed export batch, discarded staged exports. |
| Resource publication | Endpoint and original API consumer | Pending owner-bound handoff, confirmed publication, unresolved publication and revocation. |
| Caller delivery | Original API invocation boundary | One terminal caller outcome; a resource is usable only after confirmed handoff. |
| Logical resource cleanup | Guest | Revoked access, successful finalization, unresolved obligation, explicit recovery. |
| Physical custody and reclamation | Lifecycle and containment provider, if owned | Original launch obligation, verified containment, positive absence, durable retirement. |

```mermaid
flowchart LR
    C["Original consumer"] --> E["Endpoint: admission and settlement"]
    C -. optional scheduling .-> P["Pool: selection and forwarding"]
    P --> E
    E --> B["Binding: fenced operation"]
    B --> G["Guest: execution and export"]
    G --> O["Foreign object authority"]
    G --> F["Logical cleanup obligations"]
    G --> B
    B --> E
    E --> U["Owner-bound publication and routes"]
    U --> C
    L["Lifecycle and provider"] --> K["Owned containment and custody record"]
    K -. physical containment .-> G
```

Physical completion does not imply successful caller delivery. Committed exports do not imply usable host routes. Revocation does not imply finalizer success. Physical reclamation does not imply reversal of external effects. These facts remain independent across session loss, caller timeout and controller restart.

## 2. Resource identity and export transaction

The operation's request and semantic attempt IDs are allocated before dispatch and preserved across selection and forwarding. A scope-creating request proposes its scope identity before dispatch; guest-generated object identities correlate to the operation and exact scope. A request ID correlates evidence, not deduplicated execution.

A resource route binds the logical authority, authority epoch, domain ID/epoch, scope ID and generation and original owner association. For this worker profile the domain maps worker/incarnation and binds the current foreign session. Object handles additionally identify the object and kind. The local owner PID, monitor, deadline and publication confirmation token remain effect-local. Possession of a portable descriptor is not permission to use it.

```mermaid
flowchart TD
    A["Admitted resource-producing operation"] --> X["Execute guest operation"]
    X --> S["Stage new scope or object exports"]
    S --> V{Complete response valid within bounds?}
    V -->|Yes| K["Commit export batch"]
    K --> T["Send correlated terminal outcome"]
    V -->|No| D["Discard staged exports and resolve obligations"]
    D --> B{Bounded matching terminal error available?}
    B -->|Yes| R["Completed semantic or export error"]
    B -->|No| U["No reliable terminal result"]
    T --> P["Endpoint validates result and begins publication"]
```

The Guest validates the complete response, including value shape, references, encoding and size, before committing new exports. A failed export does not roll back arbitrary Python effects. If a managed cursor has advanced and its result cannot be exported, the cursor is invalidated rather than replayed. Any cleanup failure remains an independent obligation.

## 3. Owner-bound publication

`Snakepit.Worker.Publication` is the local effect contract for a resource result. Its owner, result and confirmation operation remain within the host; it is neither a guest wire message nor a persistent acceptance record. The Endpoint retains the pending association and bounds it by the original operation deadline and owner lifetime. The original consumer resolves confirmation before returning a usable resource to application code.

```mermaid
sequenceDiagram
    participant C as Original API consumer
    participant P as Pool if selected
    participant E as Endpoint
    participant B as Binding
    participant G as Guest
    C->>P: Request and original owner
    P->>E: Forward operation IDs and remaining budget
    E->>E: Validate and admit
    E->>B: Execute within remaining budget
    B->>G: Authenticated session-fenced request
    G->>G: Execute, stage, validate and commit exports
    G-->>B: Correlated terminal result
    B-->>E: Validated terminal evidence
    E->>E: Record settlement and pending publication
    E-->>P: Owner-bound Publication
    P-->>C: Forward pending result
    C->>E: Confirm current operation as original owner
    alt Confirmation resolves within valid owner and session lifetime
        E-->>C: Confirmed
        C->>C: Return usable resource at API boundary
    else Publication cannot be resolved
        E->>E: Withdraw admission and fence session routes
        E->>B: Abandon session
        C->>C: Return delivery uncertainty if still waiting
    end
```

Direct invocation omits Pool. The same original consumer and confirmation rules apply in either path. A forwarding task, proxy or Pool receiving an envelope cannot establish original-owner receipt by acknowledging it itself. Copied results containing no resources use ordinary outcome delivery without a resource acknowledgment.

Confirmation validates the owner, pending operation association, current session and deadline. A stale token, wrong owner or revoked session cannot publish a route. A confirmation failure or lost confirmation reply is handled by positive resolution of the original handoff or retirement of the affected session; an internal acknowledgment alone does not establish successful API delivery. The finite publication mechanism must cover lost forwarding, proxy death, owner death, expiry and ambiguous confirmation, including when the original owner remains alive. No usable result is exposed on an unresolved handoff.

## 4. Publication and settlement transitions

```mermaid
stateDiagram-v2
    [*] --> AwaitingSettlement
    AwaitingSettlement --> Rejected: positive non-dispatch
    AwaitingSettlement --> PendingPublication: validated committed resource result
    AwaitingSettlement --> NoPublication: terminal result without resources
    AwaitingSettlement --> RetirementRequired: unknown resource outcome
    PendingPublication --> Published: original-owner handoff resolved
    PendingPublication --> RetirementRequired: abandoned or unresolved handoff
    Published --> Revoked: release, scope close or session loss
    RetirementRequired --> Revoked: fence affected session routes
    Rejected --> [*]
    NoPublication --> [*]
    Revoked --> [*]
```

Publication is distinct from the physical settlement state. A known completed operation remains completed even when the caller observes delivery uncertainty. A proven rejection does not require publication or retirement. Once a resource is successfully returned at its authorized API boundary, discarding its descriptor is ordinary owner responsibility under the scope's lifetime rules.

```mermaid
flowchart TD
    A["Invocation accepted or possibly dispatched"] --> E["Endpoint physical settlement"]
    A --> C["Caller delivery deadline and owner lifetime"]
    E --> R{Matching terminal evidence?}
    R -->|Yes| K["Preserve completed or rejected settlement"]
    R -->|No| U["Unknown settlement and safety handling"]
    C --> D{Caller still eligible for delivery?}
    D -->|Yes| V["At most one terminal response under publication rules"]
    D -->|No| W["Abandon caller delivery"]
    K -. resource result with unresolved handoff .-> Q["Retire affected session"]
    W -. possible resource export .-> Q
    U --> Q
```

The Pool owns queue deadlines and caller-delivery accounting; Endpoint owns admitted work and its physical settlement. Expiry before proven submission can establish rejection. After possible submission, a caller timeout or stopped Pool task does not establish cessation or non-dispatch. Later matching evidence may establish physical completion without a second caller response, replay or revival of a fenced route.

The initial design publication policy retires the affected session when a possible resource export cannot be resolved. It may revoke other scopes in that session but does not authorize unrelated worker retirement. No ownerless live route remains merely because the Guest committed an export.

## 5. Session and incarnation safety

A worker ID names a logical endpoint. An incarnation identifies one foreign execution lifetime. A session grants fenced permission to use that incarnation. An authority epoch fences host-side routes. A replacement connection, session or authority epoch is not evidence of a replacement or recovered incarnation.

```mermaid
stateDiagram-v2
    [*] --> Unclaimed
    Unclaimed --> Leased: compatible authenticated claim
    Leased --> Active: admit serial operation
    Active --> Leased: known safe settlement and valid lease
    Leased --> Closing: voluntary close after drain
    Active --> Unsafe: unresolved execution or involuntary lease loss
    Leased --> Unsafe: involuntary loss or unresolved publication
    Closing --> Unclaimed: positive clean handoff
    Closing --> Unsafe: failed cleanup or uncertain quiescence
    Unsafe --> Unsafe: reconnect, new epoch or ordinary cleanup
    Unsafe --> Reclaimed: verified destruction of incarnation
    Unsafe --> Unclaimed: qualified positive recovery profile
    Reclaimed --> [*]
```

The Guest retains unsafe-incarnation facts independently of host process survival and transport health. Involuntary expiry may conservatively mark even an idle session unsafe. A voluntary Close acknowledgment establishes closure, not cleanup completion. A successful ordinary cleanup pass cannot erase a prior unresolved execution, publication or cleanup obligation. No new claim may bypass retained restrictions.

```mermaid
flowchart TD
    L["Session withdrawn or authority lost"] --> F["Fence old session and host routes"]
    F --> H{Positive clean handoff established?}
    H -->|Yes| C["Authorized new session on retained incarnation"]
    H -->|No| U["Incarnation unavailable"]
    U --> P{Qualified positive same-incarnation recovery?}
    P -->|Yes| C
    P -->|No| M{Ownership mode}
    M -->|Owned| K["Current custody and positive reclamation"]
    M -->|Attached| A["External verified replacement"]
    K --> V{Verified different incarnation?}
    A --> V
    V -->|Yes| N["Authenticate and admit replacement under new fences"]
    V -->|No or unknown| U
    C --> R["Negotiate, establish readiness and apply policy"]
    N --> R
```

A clean handoff requires withdrawal of new work, settlement of admitted work, resolved managed activities and resources, fencing of the old session and authorized new admission. Old scopes remain revoked. Trusted managed-activity evidence must cover the workload's actual quiescence contract; it does not establish cessation of arbitrary hidden native activity.

Verified replacement is the current policy after unresolved uncertainty. Owned replacement additionally requires positive reclamation under current exclusive custody; an attached Endpoint has no authority to destroy the external guest. In both modes, unavailable evidence leaves the endpoint unavailable. See [owned containment and durable custody](09_owned_custody.md).

## 6. Logical cleanup and physical reclamation

Cleanup revokes access before invoking a managed finalizer. A positively rejected close before dispatch leaves a healthy resource unchanged. Once revocation occurs, repeated close and ordinary lease or scope sweeps cannot restore usability or implicitly invoke an arbitrary finalizer again.

```mermaid
stateDiagram-v2
    [*] --> Usable
    Usable --> Usable: close positively rejected before dispatch
    Usable --> Revoked: authorized close or invalidation
    Revoked --> Finalizing: invoke managed finalizer once
    Revoked --> Resolved: no finalizer obligation
    Finalizing --> Resolved: confirmed success
    Finalizing --> Unresolved: exception or uncertain outcome
    Unresolved --> Unresolved: ordinary repeated close or sweep
    Unresolved --> Resolved: explicit retry-safe recovery succeeds
    Unresolved --> Reclaimed: positive physical destruction
    Resolved --> [*]
    Reclaimed --> [*]
```

| Event | Required consequence |
| --- | --- |
| Finalizer succeeds | Record logical cleanup as resolved; resource remains revoked. |
| Finalizer raises or outcome is uncertain | Preserve failure and unresolved obligation; quarantine when safety is unresolved. |
| Retry-safe cleanup is explicitly supported | Apply only the operation-specific contract, within its finite budget and attempt bound, with no overlapping finalization. |
| A later authorized recovery succeeds | Resolve the current obligation while retaining the prior failure in diagnostics. |
| Original containment is positively destroyed | Establish physical reclamation; do not report successful user finalization or rollback of external effects. |

The Guest owns these rules for explicit release, scope close, cursor cleanup and session retirement. Primary semantic errors and cleanup errors are independent. Where a post-dispatch failure cannot be encoded as a reliable terminal result, execution settlement remains unknown.

## 7. Future recovery profiles

Positive same-incarnation recovery after uncertainty requires a separately defined evidence contract: current recovery authority, old-session fencing, quiescence and positive resolution of relevant execution, publication and cleanup obligations. It cannot convert an unknown historical result to completed without matching evidence. Owned recovery must also preserve current custody and authenticated launch-to-peer identity.

Granular resource-publication recovery may add an owner-correlated lookup or release operation over stable operation and export identities. Its authorization, retention, result resolution and abandonment rules must establish recovery without replaying resource creation. Durable job acceptance and result ownership form a separate profile rather than changing synchronous invocation semantics.

The [distributed execution profile](../future/05-distributed-execution.md) extends these same contracts to authenticated remote owner sessions. Authority placement and remote delivery do not change the Guest's resource ownership or the Endpoint's admission and settlement authority.

Next: [Owned containment and durable custody](09_owned_custody.md).

## Foundation refinement

The depicted worker is one resource lifetime domain. Native-local resource profiles require separate publication and release guarantees. See [foundations](../20261219/foundations.md).
