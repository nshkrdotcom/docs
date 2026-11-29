# 08 — Resource publication and incarnation recovery

[Architecture index](../README.md) · [Lifetime contracts](../evolution-contracts.md) · [Interfaces](../interfaces.md)

## 1. Four independent facts

| Fact | Authority | Terminal meaning |
| --- | --- | --- |
| Physical execution settlement | Endpoint, based on correlated binding/guest evidence | Rejected, completed (value or semantic error), or unknown |
| Guest export transaction | Guest | Staged exports committed or discarded after full response validation |
| Caller publication and delivery | Original owner and Endpoint | Resource usability confirmed, or unresolved handoff requiring retirement |
| Cleanup and reclamation | Guest for logical cleanup; Lifecycle/provider for physical custody | Confirmed, unresolved, explicitly recovered, or physically reclaimed |

A fact in one column never establishes an unrelated fact. A completed invocation can have undelivered output, failed cleanup or a revoked resource. A caller deadline does not establish physical cancellation. Pool loss does not establish guest loss.

## 2. Direct and pooled publication sequence

```mermaid
sequenceDiagram
    participant C as Original API caller
    participant P as Optional Pool proxy
    participant E as Endpoint
    participant B as Binding
    participant G as Guest
    C->>P: Request, owner, budget
    P->>E: Preserve identity and original owner
    E->>E: Admit; reserve operation correlation
    E->>B: Invoke within remaining budget
    B->>G: Authenticated fenced request
    G->>G: Execute, stage exports, validate full frame
    G->>G: Commit export batch
    G-->>B: Matching completed outcome
    B-->>E: Validated terminal
    E->>E: Install pending route; monitor owner and deadline
    E-->>P: Core.Publication envelope
    P-->>C: Forward without confirmation
    C->>E: Confirm as original owner
    alt Current owner, operation, fence and deadline; confirmation resolved
        E-->>C: Confirmed usable result
    else Unresolved delivery or invalid confirmation
        E->>E: Revoke routes and retire session
        E->>B: Abandon; stop lease renewal
    end
```

The direct path omits Pool. `Core.Publication` is effect-local and not a new wire message. It holds the result and bounded owner-specific confirmation. A resource operation allocates logical request/attempt identity before dispatch and proposes scope identity where applicable. Guest-generated handles correlate to the same operation and existing scope. The Endpoint retains the association until publication resolves. A copied scalar outcome uses ordinary settlement, not a publication acknowledgment.

## 3. Pending publication state

```mermaid
stateDiagram-v2
    [*] --> AwaitingSettlement
    AwaitingSettlement --> Rejected: positive non-dispatch
    AwaitingSettlement --> PendingPublication: matching resource result
    AwaitingSettlement --> Retirement: unknown resource outcome
    PendingPublication --> Confirmed: original owner receipt positively resolved
    PendingPublication --> Retirement: owner loss, deadline or session loss
    PendingPublication --> Retirement: abandoned or uncertain confirmation
    Confirmed --> Revoked: subsequent session loss or release
    Retirement --> Revoked: local routes fenced
    Revoked --> [*]
    Rejected --> [*]
```

The handoff must cover response and confirmation-reply loss, including a proxy dying while the caller remains alive. A stale token, wrong owner or old session cannot establish usability. A positively rejected create does not retire a healthy session. Once actual receipt is established, voluntarily discarding the resource is the owner's responsibility. No live route survives unresolved publication merely because a guest committed it. Unknown delivery never changes a previously established physical completion into a rejection.

Pool accounts for queueing and delivery abandonment; Endpoint owns the admitted attempt and physical deadline. The API exposes at most one terminal response. A late matching result may establish physical completion for diagnostics and recovery without replaying, reviving a token or delivering a second result.

## 4. Lease and incarnation safety

```mermaid
stateDiagram-v2
    [*] --> Unclaimed
    Unclaimed --> Leased: authenticated compatible Hello
    Leased --> Active: serial admission
    Active --> Leased: matching settlement and lease valid
    Leased --> Closing: voluntary close after drain
    Active --> Unsafe: loss, expiry or unresolved execution
    Leased --> Unsafe: involuntary expiry or publication uncertainty
    Closing --> Unclaimed: positive clean handoff and successful cleanup
    Closing --> Unsafe: failed cleanup or unproven quiescence
    Unsafe --> Unsafe: reconnect, new host epoch, cleanup sweep
    Unsafe --> Replaced: verified different incarnation
    Unsafe --> Unclaimed: qualified positive same-incarnation recovery
    Replaced --> [*]
```

Unsafe state survives loss of the host controller or transport session. Ordinary Hello, a different host authority epoch or successful cleanup of some obligations does not clear unsafe state. A clean handoff requires withdrawal, completion of admitted work, resolved managed activities and resource obligations, a fenced old session and authorized new admission. Old scopes never revive. Same-incarnation recovery after uncertainty is a conditional profile requiring positive evidence for all relevant obligations and quiescence. Owned recovery additionally requires valid custody and peer binding. The default after unresolved uncertainty is verified replacement, not reconnection.

## 5. Cleanup is monotonic

```mermaid
stateDiagram-v2
    [*] --> Usable
    Usable --> Revoked: authorized release or invalidation
    Revoked --> Finalizing: one managed finalizer invocation
    Finalizing --> Resolved: success confirmed
    Finalizing --> Unresolved: exception, timeout or unknown
    Unresolved --> Unresolved: ordinary sweep or repeated close
    Unresolved --> Resolved: explicit qualified retry-safe recovery
    Unresolved --> Reclaimed: positive physical destruction
    Resolved --> [*]
    Reclaimed --> [*]
```

Revoke before finalizer lookup or execution. Preserve the primary error and cleanup failure separately. Failed arbitrary finalizers are never implicitly replayed. Explicit retry-safe operations may have bounded attempts and no overlap; a later success resolves the obligation while retaining failure history. Physical destruction may reclaim contained resources without proving a Python finalizer succeeded or an external effect was undone.
