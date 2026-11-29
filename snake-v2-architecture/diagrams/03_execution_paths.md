# 03 — Execution paths

**Reading guide:** functional and state diagrams specify target contracts; the source alignment note identifies the current implementation subset and proof limits.

[Architecture index](../README.md) · [Decisions](../decisions.md)

## 1. Same invocation contract, three target choices

```mermaid
flowchart LR
    F[Dynamic call or generated binding] --> C[Context + explicit ABI]
    C --> L[Runtime / Python.lower]
    L --> Q[Core.Request]
    Q --> X[Configured Executor]
    X -->|worker| E[Endpoint]
    X -->|pool| P[Pool Service]
    X -->|custom| S[Custom Service]
    P --> E
    S --> E
    E --> B[Binding]
    B --> G[Guest]
```

A copied-value direct call needs no pool and no scope. Explicitly managed sets of workers are several direct targets, not a mandatory scheduler. Local resolver options remain effect-local; `Target` names a logical authority/selector and optional placement, not a PID or network address.

## 2. Direct invocation

```mermaid
sequenceDiagram
    participant A as Caller
    participant R as Bridge Runtime
    participant X as Local Executor
    participant E as Endpoint
    participant B as Binding / Session
    participant G as Guest
    A->>R: context, descriptor, args, kwargs
    R->>R: ABI, generation approvals, lower and validate
    R->>X: target, request, local options
    X->>E: resolve current service; original caller
    E->>E: capability, suitability, scope and serial admission
    alt rejected before dispatch
        E-->>R: matching rejected outcome
    else accepted
        E->>B: supervised bounded execute
        B->>G: authenticated session-fenced request
        G->>G: authorize, execute, encode and commit
        G-->>B: terminal response
        B-->>E: correlated outcome or transport evidence
        E-->>R: completed or unknown
    end
    R-->>A: Outcome
```

The endpoint's supervised task protects its OTP mailbox from blocking transport I/O, not from arbitrary foreign effects. Budget remaining is recalculated at effect boundaries; no cross-machine absolute monotonic clock. A timeout after possible dispatch is unknown, not permission to retry. If the call produces a live resource, the caller must have an authorized scope and the result may be unusable after a later session loss.

## 3. Eligibility and workload readiness

```mermaid
stateDiagram-v2
    [*] --> Unready
    Unready --> ProtocolReady: validated binding hello
    ProtocolReady --> WorkloadReady: no warmup or successful admitted warmup
    ProtocolReady --> Unavailable: required warmup fails
    ProtocolReady --> Quarantined: uncertain warmup
    WorkloadReady --> Draining: explicit drain
    WorkloadReady --> Unavailable: idle session loss
    WorkloadReady --> Quarantined: unknown execution or failed cleanup
    Draining --> Unavailable: drain completes or invalidates
    Draining --> Quarantined: uncertain execution or cleanup failure
    Unavailable --> ProtocolReady: valid replacement connection
    Quarantined --> ProtocolReady: approved replacement incarnation
```

This is the logical state model; the source represents readiness/admission/transport as derived dimensions. `:available` versus `:busy` is a point-in-time admission fact, not a structural event stream. Busy flicker stays out of the subscription. A configured warmup runs through ordinary bounded attempt machinery while new workloads are refused; no auxiliary scheduler. Versioned namespace support, host-local `Requirements`, current caller/scope and request limits are enforced at Endpoint, not trusted solely because a Pool selected a candidate.

## 4. Pool path: selection without physical reservation

```mermaid
sequenceDiagram
    participant P as Pool
    participant X as Executor
    participant E as Endpoint A
    participant F as Endpoint B
    P->>X: subscribe(A), subscribe(B)
    X->>E: monitored subscription
    E-->>P: token, initial eligibility
    X->>F: monitored subscription
    F-->>P: token, initial eligibility
    E-->>P: structural eligibility change (if any)
    Note over P: queue bounds, local reservations, requirements, rank
    P->>X: invoke A, remaining budget
    X->>E: final atomic admission
    E-->>P: matching rejected busy
    alt unscoped, retryable non-dispatch, time and untried B
        P->>X: select B; same request and attempt correlation
        X->>F: final atomic admission
        F-->>P: matching completed / rejected / unknown
    else no safe alternate
        Note over P: settle without replay
    end
```

Pool owns only its queue and in-flight accounting. Snapshots carry identity and sequence; source death removes the cached view and resubscription obtains a fresh source/token. Structural updates do not reserve physical capacity and do not require acknowledgement credit. `Policy.select/4` ranks suitable candidates supplied by the pure Model; invalid policy results cannot add a member or bypass affinity. A stale observation may cause a safe rejection, never authorize a stale endpoint. A custom executor without observation support can handle basic direct selection but cannot claim unsupported suitability evidence.

Automatic reselection is limited to validated matching unscoped invocation rejections with positive non-dispatch evidence, recognized reason, live caller, remaining budget, and an untried member. It is not automatic replay of a completed/error/unknown foreign effect, and scope creation is not included. No new attempt ID is allocated simply for candidate selection.

## 5. Scoped calls and drain

```mermaid
flowchart TD
    Open[Confirmed scope creation on worker A] --> S[Scope: authority / epoch / worker / incarnation / owner]
    S --> Calls[Later invoke, release or close]
    Calls --> P[Pool affinity or direct target]
    P --> E[Original endpoint A]
    E --> G[Original Guest resource authority]
    Ex[Exclude A from new work] -. does not remove affinity .-> P
    Drain[Endpoint drain] -. restrict new workload .-> E
    E -. session loss or quarantine .-> Rev[Local access revoked; cleanup truth separate]
```

New work can exclude A while cleanup routing remains. `:wait` permits existing scoped work; `:close_scopes` closes owned scopes after admitted work; `:invalidate` revokes local access. Draining does not itself prove cleanup or cessation. Cleanup controls ignore ordinary deployment suitability restrictions but still validate owner/scope and trust profile. Existing resource obligations are not moved to B.

## 6. Attached remote and alternative service paths

A remote worker changes Binding configuration and external lifecycle ownership, not generated binding semantics or portable target placement. Local direct, local attached, local verified owned and remote attached workers use the same call contract. Authentication is required; named loopback insecure mode is an explicit local test exception. The initial gRPC schema has four unary RPCs and pull cursors, not a push stream. A future binding or language guest must enforce the corresponding fences and advertise its actual profile.

Next: [Runtime ownership and supervision](04_runtime_ownership_and_supervision.md).

### Resource publication on the direct and pooled paths

The selected implementation uses an owner-bound local confirmation, not a semantic result acknowledgment or a new wire RPC. For a resource result the Endpoint returns a `Core.Publication` envelope, retains original operation/owner/session/deadline and monitors the owner. The Pool only forwards; the original API consumer confirms at Endpoint. A failed/lost/stale handoff retires the affected session by default. Copied values follow ordinary settlement. See the concrete sequence in [current interfaces](../current-interfaces.md#3-execution-publication-and-session-transitions). Confirm/reply loss and competing task/deadline events remain mandatory deterministic acceptance cases. No local proxy completion proves Python cessation.
