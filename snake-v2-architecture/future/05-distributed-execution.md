# Distributed Snakepit execution

> **Design status:** future or separately qualified capabilities. The [current source baseline](../current-state.md) distinguishes actual implementation from these proposals. Do not treat examples or API shapes below as currently shipped interfaces.


[System architecture](../README.md) · [Future capabilities](README.md) · [Interface contracts](../interfaces.md) · [Functional core](../diagrams/12_functional_core.md) · [Failure boundaries](../diagrams/05_distribution_and_failure_boundaries.md)

## 1. Execution profiles

Distributed execution allows a Snakepit client to invoke a service whose execution authority resides on another BEAM node. Authority placement is independent of foreign guest placement. The distributed execution protocol is language-neutral; SnakeBridge uses it through the ordinary neutral execution interface.

| Profile | Authority placement | Execution contract |
| --- | --- | --- |
| Local synchronous | Local BEAM authority; local or remote foreign guest | Bounded invocation, correlated outcomes and scoped resources |
| Distributed synchronous | Local or remote BEAM authority; local or remote foreign guest | Same invocation and resource semantics, with authenticated inter-node routing and owner sessions |
| Durable distributed jobs | Explicit job authority and durable state; execution through local or distributed Executor | Persistent acceptance, authorized status and result retrieval, declared recovery and replay semantics |

The [first Direct build](../initial-build.md) covers local synchronous execution with local guests. [Single-host durable jobs](../local-jobs.md) belong to the optional Full jobs profile. Distributed synchronous execution and distributed durable jobs are future profiles. Each has its own support and configuration boundary.

Distributed synchronous execution requires neither a global scheduler nor a replicated Pool, shared guest heap, global resource registry or durable job store. Host integrations determine membership, placement, deployment orchestration and any exclusive distributed claim mechanism. Exclusive authority must be established at the controlled resource before a profile offers authority transfer or automatic failover.

## 2. Functional core and distributed effect shell

The functional core defines portable execution identities, value validation, resource affinity, requirements, outcome correlation and deterministic settlement. The effect shell performs authority resolution, service invocation, admission, transport, monitoring, deadlines and custody. Distribution belongs to the effect shell.

```mermaid
flowchart TB
    App["Application / SnakeBridge Context"] --> X["Core.Executor port"]
    X --> Local["Local Executor"]
    X --> Dist["Distributed Executor"]
    Local --> Resolver["Local authority resolver"]
    Dist --> Place["Host placement resolver"]
    Place --> Ingress["Authenticated remote service ingress"]
    Ingress --> Resolver
    Resolver --> P["Pool service"]
    Resolver --> E["Endpoint service"]
    P --> E
    E --> B["Core.Binding port"]
    B --> Guest["Foreign guest"]
    E --> Custody["Lifecycle / custody provider"]
    Custody -. containment .-> Guest
    subgraph Core["Snakepit functional core"]
        Data["Target, Request, Outcome, Scope, Handle"]
        Rules["Validation, requirements, Attempt reducer"]
    end
    Data --- Rules
    X -. portable contracts .-> Data
    E -. facts and decisions .-> Rules
    P -. structural eligibility .-> Rules
```

The Executor is the location-independent application port. The Service is the authority-local execution port. The Binding is the foreign communication port. None of these interfaces grants custody or physical admission by itself.

| Local contract | Distributed realization |
| --- | --- |
| `Core.Target` | Logical authority, service selector and portable placement label |
| `Core.Executor` | Placement-aware invocation and scope routing; authenticated forwarding where remote |
| `Core.Service` | Service resolved and invoked inside its owning authority |
| `Core.Binding` | Foreign guest communication at the execution authority, independently of client placement |
| `Core.Attempt` | Deterministic local settlement from correlated observations; no transport or distributed state |
| `Core.Request`, `Core.Outcome` | Bounded invocation and outcome data, preserving identity across every boundary |
| `Core.Scope`, `Core.Handle` | Inert resource identities tied to original authority, epoch, incarnation and owner |
| `Core.Eligibility`, `Core.Requirements` | Structural observations and eligibility predicates; not reservations |
| `Snakepit.Worker.Publication` | Authority-local confirmation contract, bridged by an owner-bound remote publication protocol |

Core.Executor requires invoke/3. The resource group (open_scope/3, close_scope/3, release/4) and eligibility group (describe/2, subscribe/3, unsubscribe/3) are optional. Remote authority placement cannot manufacture support for either group.

The distributed effect shell does not introduce another physical admission owner. Endpoint owns admission and physical settlement, Pool owns selection and local reservation accounting, Binding owns communication and session events, Lifecycle owns authorized containment and custody, and the guest owns foreign resources. SnakeBridge retains its semantic ABI and its use of the Executor port.

## 3. Placement and authority resolution

```mermaid
flowchart LR
    subgraph A["BEAM A — client"]
        Client["Application / Context"] --> X["Distributed Executor"]
        X --> O["Owner-session adapter"]
        X --> Resolve["Host placement resolver"]
    end
    subgraph B["BEAM B — execution authority"]
        I["Authenticated service ingress"] --> R["Authority-local resolver"]
        R --> P["Optional Pool"]
        R --> E["Endpoint"]
        P --> E
        E --> T["Binding"]
        E --> L["Lifecycle / custody"]
    end
    Resolve -. authenticated route .-> I
    O <-->|owner-session protocol| I
    T <-->|foreign guest protocol| G["Guest"]
    L -. verified containment if owned .-> G
```

`Target.authority_id` identifies the logical authority. `Target.selector` identifies a worker, pool or supported custom service. `Target.node` selects the placement of that authority; `:local` denotes the selected local runtime, while a non-local binary label is resolved under host policy. A placement label is neither a network address nor an authentication credential.

The local Executor rejects unsupported placement. A distributed Executor resolves the target to an authenticated route, verifies that the destination represents the requested authority and forwards the operation through its ingress. Ingress resolves the service within that authority and calls its local Service port. Local service handles, PIDs, Registry references and closures remain local.

Unscoped invocations resolve according to current placement policy. Scoped operations resolve according to their original affinity and current authorization, not the placement of a replacement worker or pool member. A changed routing record does not transfer resource ownership. The resolver distinguishes absence of a route from failure after possible submission.

## 4. Inter-node contract and owner authority

The inter-node protocol is distinct from the Binding protocol used to communicate with foreign guests. It has its own version negotiation, closed message shapes, bounds, authenticated peer identities and authorization policy. The profile defines which service operations, observation operations and resource lifetimes it supports. An unsupported contract or capability is rejected before admission.

| Identity | Meaning |
| --- | --- |
| Authority and placement | Logical service destination and resolved route |
| Authority epoch | Fence for the current endpoint authority; distinct from placement membership |
| Worker and incarnation | Execution owner and actual foreign lifetime |
| Foreign binding and session | Communication and permission to execute at the guest |
| Remote owner session | Authenticated principal and originating owner association, issued and validated by the destination authority |
| Request and attempt | Correlated logical operation and semantic execution attempt |
| Selection identity | A particular routing/eligibility decision, independent of execution identity |
| Scope and handle | Exact owner, authority, epoch, resource domain/epoch, scope membership and generation |
| Publication correlation | Original owner session, operation and export identity, current fences and finite lifetime |
| Observation identity | Source, epoch, subscription and sequence of advisory structural facts |

The protocol authenticates both the calling principal and destination authority. It authorizes the selected service, operation namespace, requirements and resource access; limits message sizes, ingress, outstanding calls, owner sessions and publication state; and protects confidentiality and integrity under the deployment trust policy. Cluster membership, BEAM node visibility, node cookies, owner strings and trace IDs do not independently establish resource authorization.

Portable contracts cross the boundary through bounded, validated encodings. Executable terms, arbitrary atoms, PIDs, local references, service handles, confirmation functions, local monotonic clock readings and trusted local caller metadata are not portable protocol fields.

### Owner sessions

```mermaid
stateDiagram-v2
    [*] --> Establishing
    Establishing --> Active: authenticated owner association
    Establishing --> Closed: rejected or expired
    Active --> Active: authorized renewal
    Active --> Revoking: definitive owner loss or withdrawal
    Active --> Revoking: bounded lease expires
    Revoking --> Closed: admission fenced; cleanup resolved or obligation retained
    Closed --> [*]
```

A caller-side adapter monitors the original local owner. The destination maintains a trusted authority-local owner association for the authenticated owner session. An authority-local proxy may represent that association to the existing Service interface, including its trusted `:caller` metadata. The proxy is not the original remote PID and receives no authority from request-supplied process metadata.

The owner session has a finite lease, explicit renewal and revocation, and scope-specific authorization. Renewal does not extend an existing invocation deadline. Definitive caller loss withdraws its association; communication loss that prevents definitive notification is resolved by bounded lease expiry. Expiry fences further use and initiates the ordinary cleanup and uncertainty policy. Expiry is not evidence of guest quiescence or physical destruction.

The authority-local association must remain valid for the lifetime of its authorized resources, not merely the forwarding task or network connection. Reconnection may resume an owner association only if the profile positively establishes continuity of the same authenticated owner session and all applicable fences. A replacement owner session cannot adopt old scopes merely by reusing an owner ID. Delegation, ownership transfer and live scope migration require a separate contract.

## 5. Invocation, admission and settlement

```mermaid
sequenceDiagram
    participant C as Original caller
    participant X as Distributed Executor
    participant I as Remote ingress
    participant S as Endpoint or Pool Service
    participant E as Endpoint
    participant G as Guest
    C->>X: Target, Request and finite budget
    X->>X: Resolve route and owner association
    X->>I: Authenticated invocation, IDs and remaining duration
    I->>I: Validate contract, authorization and fences
    I->>S: Service invocation with local owner association
    S->>E: Route original affinity or select eligible worker
    E->>E: Atomic admission and final requirements check
    alt Proven non-dispatch
        E-->>S: Correlated rejected outcome
    else Admitted
        E->>G: Fenced foreign operation
        G-->>E: Terminal result if available
        E-->>S: Correlated outcome or resource publication
    end
    S-->>I: Forward original settlement
    I-->>X: Authenticated correlated delivery
    X-->>C: Single caller settlement
```

A selected Pool executes its ordinary bounded ingress, queueing, selection and reservation policy at the owning authority. Cross-authority selection, where supported, ranks structural observations from explicitly authorized candidates. Selection and reservation are advisory accounting, never physical capacity grants. Endpoint performs the same final admission, readiness, requirements, scope and fence checks regardless of the routing path.

Request and attempt identities are allocated at the originating effect boundary and preserved across forwarding. Selection observations have independent identity. Correlated results are validated at each boundary. Intermediate acknowledgments of acceptance, forwarding or transport receipt are not execution settlements.

| Caller settlement | Evidence |
| --- | --- |
| `rejected` | Positive evidence that the correlated operation was not dispatched |
| `completed` | Valid matching terminal result, including a semantic error from executed work |
| `unknown` | Neither non-dispatch nor a matching terminal result is established at the caller boundary |

The caller-side attempt and the owning Endpoint can observe different facts. A terminal reply lost on the inter-node path may leave the caller with `unknown` while the Endpoint retains a known physical completion. The pure settlement contract applies to each observer's evidence. Late evidence may inform physical resolution and diagnostics; it does not produce a second caller settlement.

Unscoped reselection is permitted only after authenticated, correlated positive non-dispatch evidence, to an untried eligible candidate within the original budget. Unknown or completed operations are not automatically replayed. Scope creation and scoped work are not automatically reselected. Duplicate identities are not proof of deduplication, and ordinary synchronous execution does not provide exactly-once effects.

### Deadlines and control progress

The original caller owns the ultimate delivery deadline. Each hop consumes the remaining duration using its own monotonic clock and imposes a local finite deadline. Queueing, route resolution, owner-session acquisition, service admission and response delivery consume the original budget. Connection and lease negotiation have their own bounded control budgets but cannot reset an invocation's remaining duration.

The inter-node protocol defines transit allowance and message validity under its timing model. Absolute monotonic timestamps from different nodes are not directly comparable. A remaining duration carried in a message cannot by itself account for arbitrary unobserved network delay. The origin enforces its deadline independently; remote work and caller delivery may settle at different times. Expiry at either boundary is not proof of cessation at another boundary.

Control traffic for owner-session expiry, admission withdrawal, observation invalidation and resource abandonment must retain bounded progress even when the data path is saturated. A disconnected caller has no unlimited claim on queue slots, publication state or proxy lifetime.

## 6. Resource affinity and publication

Scope creation establishes an owner association at the actual execution authority. Every subsequent scope operation and handle use resolves the original authority ID, authority epoch, resource domain ID and epoch, scope identity, generation and owner association. Worker-specific routes also validate the actual worker/session fence. Access is validated against current session state and exact scope membership. The optional pool route does not confer authority over another worker.

A scope or handle is a descriptor, not a bearer credential, a serialized guest object or a transferable reference to a shared heap. Replacing a worker, moving a placement label or renewing an inter-node connection does not migrate live resources.

### Owner-bound publication protocol

```mermaid
sequenceDiagram
    participant C as Original consumer
    participant X as Owner-side adapter
    participant I as Authority ingress
    participant E as Endpoint
    participant G as Guest
    C->>X: Resource-producing operation
    X->>I: Owner session, operation IDs and budget
    I->>E: Authority-local owner-bound request
    E->>G: Fenced execution
    G->>G: Commit exports after terminal-frame validation
    G-->>E: Correlated resource result
    E-->>I: Authority-local pending Publication
    I-->>X: Pending portable export and correlation
    X->>X: Original consumer receipt and validity checks
    X->>I: Owner-bound confirmation
    I->>E: Confirm under original local association
    E-->>I: Confirmation result
    I-->>X: Authenticated confirmation result
    alt Publication resolved at original API boundary
        X-->>C: Usable scope or handle
    else Deadline, abandonment or uncertain publication
        X-->>C: Unknown publication leaves no usable descriptor
        X-->>I: Correlated abandonment if reachable
        I->>E: Resolve or retire affected session
    end
```

The remote protocol transports only bounded resource descriptors and publication correlation. `%Snakepit.Core.Publication{}` and its confirmation function remain at the owning authority. The ingress can translate an authenticated original-owner receipt into a local confirmation through the trusted owner association; receipt by ingress, forwarding task or transport does not substitute for the originating consumer.

Resource publication separates four facts:

| Fact | Authority |
| --- | --- |
| Foreign operation settled and exports committed | Guest and Endpoint |
| Pending host resource routes associated with the original owner | Endpoint |
| Confirmed resource delivery at the original API boundary | Original consumer adapter |
| Abandonment, revocation and unresolved cleanup | Endpoint and Guest, under the relevant owner/session fences |

The protocol correlates publication to the original request and attempt, scope/export identity, owner session, destination authority, session fence and finite deadline. A scope-open operation returns `{:ok, scope}` only after confirmed publication; uncertain creation returns `scope_open_unknown` without a usable descriptor. Ordinary copied results do not require a resource publication handshake.

A lost final confirmation reply may leave the Endpoint and original consumer with different publication knowledge. Acknowledgment by one side does not establish delivery to the other. The consumer does not expose the resource after uncertain confirmation. The protocol must retain enough bounded delivery/abandonment correlation to resolve that uncertainty, including after the local confirmation function has returned. Definitive abandonment, unresolved publication expiry or owner-session loss invokes conservative retirement of the affected guest session when publication cannot be positively resolved. A healthy inter-node connection or continued owner-session renewal cannot silently clear an unresolved publication.

The default resolution is retirement, route revocation and cleanup under the [lifetime contracts](../evolution-contracts.md). A future granular recovery protocol may support authenticated owner-correlated lookup or release of a particular export; it does not replay creation, transfer ownership or change the neutral resource identity.

Owner loss fences its resources and initiates scoped cleanup according to the same rules as local ownership loss. If the original authority cannot validly act, local usability is revoked and unresolved obligations remain with the recovery authority. Physical reclamation, logical cleanup and caller delivery are independent facts.

## 7. Structural observations and cross-authority selection

An observation adapter may implement the optional Executor description and subscription operations for remote services. It maps authenticated portable observation streams to the local subscription contract; subscription references, source PIDs and monitor references remain effect-local.

```mermaid
flowchart LR
    E1["Authority A: Endpoint"] --> O1["Structural observations"]
    E2["Authority B: Endpoint"] --> O2["Structural observations"]
    O1 --> A["Observation adapter"]
    O2 --> A
    A --> S["Selector / local Pool"]
    S --> R["Route selected attempt"]
    R --> E1
    R --> E2
    E1 -. final admission .-> G1["Guest A"]
    E2 -. final admission .-> G2["Guest B"]
```

A snapshot includes fenced endpoint identity, readiness, lifecycle, transport and admission state, capabilities and bounded resource facts. Changes carry source, epoch and sequence correlation. Loss of the source invalidates its advisory eligibility; reconnect establishes a valid baseline under a current observation identity. Stale updates cannot restore eligibility. A remote snapshot can remain stale even while its connection is live.

Independent selectors do not acquire shared capacity by observing availability. Endpoint remains the only physical admission authority. No global fairness, globally atomic reservation or shared queue ordering is implied. A profile that offers such additional guarantees must define and own the corresponding coordination separately from the functional core.

## 8. Failure boundaries and partitions

| Event | Caller and routing behavior | Execution and resource authority |
| --- | --- | --- |
| Route unavailable before submission | Correlated rejection if non-dispatch is established | No claim on absent target |
| Delivery lost after possible submission | Unknown unless valid matching terminal or positive non-dispatch evidence exists | Original Endpoint may still execute; no automatic replay |
| Original caller times out or dies | No later successful delivery on that attempt; abandon unresolved publication | Expire or revoke owner association as appropriate; retain physical settlement facts |
| Remote owner session expires | Resource use through that association is unavailable | Fence access, initiate cleanup; expiry does not establish cessation |
| Observation source disappears | Invalidate advisory eligibility | Endpoint capacity and custody are unchanged |
| Execution authority restarts | Old epoch and resource routes invalid | Recover original custody obligations; positive guest evidence or replacement before readmission |
| Inter-node partition | No inferred non-dispatch, automatic ownership transfer or resource migration | Respect exclusive authority; fail closed where authority or safety cannot be proved |
| Foreign guest session fails independently | Ordinary guest failure and outcome semantics | Apply incarnation, cleanup and quarantine rules; inter-node health does not repair guest state |

```mermaid
flowchart TB
    Loss["Connection, node or authority loss"] --> Evidence{"Positive correlated evidence?"}
    Evidence -->|Non-dispatch| Reject["Rejected"]
    Evidence -->|Matching terminal| Complete["Completed physical result"]
    Evidence -->|Neither| Unknown["Unknown at observer"]
    Complete --> Publication{"Unresolved resource delivery?"}
    Publication -->|Yes| Withdraw["Withdraw affected session admission"]
    Unknown --> Safety{"Execution or cleanup safety unresolved?"}
    Safety -->|Yes| Withdraw
    Withdraw --> Recover["Resolve original obligations or replace incarnation"]
    Publication -->|No| Keep["Retain known settlement"]
    Safety -->|No| Keep
```

Loss of a caller-to-authority connection does not itself prove loss of the foreign guest session. A destination that retains valid execution authority may settle previously admitted work. It cannot bypass owner expiry, delivery uncertainty or applicable guest safety rules. Network partition handling preserves known facts instead of treating node membership as an execution or cleanup oracle.

## 9. Authority transfer, recovery and custody

Placement, authority, guest incarnation and physical containment have independent lifetimes. Authority transfer fences the prior admission owner. Custody transfer establishes exclusive control of the actual recorded containment. Reclamation is performed only by a provider authorized to act on that containment.

```mermaid
flowchart TD
    Move["Authority relocation or replacement"] --> Fence["Withdraw and fence old admission"]
    Fence --> Claim{"Exclusive authority established?"}
    Claim -->|No| Hold["Unavailable; retain obligations"]
    Claim -->|Yes| Safe{"Positive quiescence and clean handoff or qualified recovery?"}
    Safe -->|Yes| Retain["Retain verified incarnation"]
    Safe -->|No| Replace["Authorized reclamation or verified external replacement"]
    Replace --> Verify{"Fresh incarnation positively verified?"}
    Verify -->|No| Hold
    Verify -->|Yes| Establish["Establish current authority epoch and session"]
    Retain --> Establish
    Establish --> Ready["Peer authentication, compatibility and workload readiness"]
    Ready --> Admit["Admit under current fences; old scopes invalid"]
```

A placement service may select the destination for an authority but does not, by selection alone, exclude the previous owner. Host-selected coordination must enforce the required fencing at the actual controlled resource. Leader election, node-down notices, expired distributed locks, changed DNS records, new service registration and fresh host epochs are not evidence that previously admitted execution stopped.

An owned worker retains its original durable containment obligation until authorized positive reclamation and record retirement. Custody uses the exclusive recovery-store and provider contracts in [owned containment and durable custody](../diagrams/09_owned_custody.md). A remote attached guest grants session access but no operating-system reclamation rights. If an authority cannot establish the applicable exclusive claim, it cannot perform unilateral destructive recovery or readmit the uncertain incarnation.

Verified replacement is the default after unresolved execution, cleanup or publication uncertainty. Clean voluntary handoff and qualified positive same-incarnation recovery remain possible under the lifetime contracts. Neither a fresh owner session nor a fresh guest lease clears uncertainty from an older execution. Old scopes are revoked rather than silently migrated. A preserved incarnation still requires current authentication, capability checks, valid authority and the profile's readiness policy.

## 10. Durable distributed jobs

A durable job profile defines an explicit asynchronous submission contract. Its authority owns persisted acceptance, execution attempts, authorized result publication, status, retention, cancellation and recovery. It invokes ordinary neutral execution ports for individual execution effects.

```mermaid
flowchart LR
    Client["Job client"] --> Submit["Authenticated submit"]
    Submit --> Store["Durable job authority / store"]
    Store --> Runner["Authorized job runner"]
    Runner --> X["Core.Executor"]
    X --> E["Endpoint and guest"]
    E --> Outcome["Correlated attempt outcome"]
    Outcome --> Runner
    Runner --> Store
    Client -->|status / result / cancel| Store
```

| Job contract | Required semantics |
| --- | --- |
| Acceptance | Persistent job identity and authoritative acceptance evidence; explicit handling of lost submit replies |
| Execution attempts | Correlated execution identities and declared authorization, timeout and replay policy |
| Recovery | Reconcile persisted job state with known attempt settlements and unresolved effects |
| Result publication | Authorized retrieval, result identity, declared durability and retention; no implicit live-resource transfer |
| Cancellation | Requested, confirmed or unresolved cancellation, with an explicit effect boundary |
| Retention and deletion | Defined result expiry, abandonment and administrative recovery policy |

Durable acceptance does not prove completion of a foreign operation. Persistence of an unknown outcome does not make it replayable. A job may use application checkpoints, transactional effects or operation-specific idempotency, but arbitrary guest state and external side effects cannot be reconstructed from request IDs or traces.

A durable copied result is distinct from a live scoped resource. A job profile exposing live resources must establish its own explicit live owner association, affinity and lifetime; a persisted handle cannot restore ownership after expiry or replacement. Durable execution does not imply heap migration or automatic resumption of arbitrary Python code.

The job authority's storage, crash ordering, deduplication, coordination and recovery mechanisms belong to that profile, not to `Core.Attempt`, Endpoint admission or ordinary synchronous outcome semantics. Durable execution can use local or distributed synchronous authority without changing the Python descriptor ABI.

## 11. Distributed profile conformance

A supported distributed synchronous profile satisfies the following behavioral contracts in addition to the [system requirements](../requirements.md), [lifetime contracts](../evolution-contracts.md) and applicable [qualification cases](../qualification.md).

| Concern | Required behavior |
| --- | --- |
| Placement | Local and remote services share invocation and scope semantics. Unsupported placement is explicit. |
| Protocol separation | Inter-node service ingress and foreign Binding are independently negotiated and authenticated. |
| Functional core | Portable contracts and deterministic settlement retain their meaning. Local process objects never become portable values. |
| Authentication and owner sessions | Untrusted, stale or expired associations cannot invoke or use resources. Owner proxies cannot outlive authorized association. |
| Correlation and replay | Lost request or terminal delivery preserves rejected/completed/unknown distinctions; no unsafe automatic replay. |
| Publication | Resource delivery is bound to the original consumer; uncertain final delivery cannot expose a usable descriptor or leave an unresolved export indefinitely. |
| Affinity | Placement changes, restart and replacement never revive or relocate old scope identities. |
| Admission | Stale observations, concurrent selectors and independent pools cannot duplicate physical capacity. |
| Deadlines and backpressure | No forwarding hop resets the original budget; ingress and control state are bounded. |
| Partitions and owner loss | No inferred cessation, clean handoff or custody transfer from communication failure. |
| Authority transfer | Old admission is fenced; original custody obligations remain authoritative; readmission requires verified safety or replacement. |
| Durable jobs, where supported | Persistent acceptance and retrieval, explicit attempt recovery and declared replay semantics remain separate from synchronous invocation. |

Distributed execution preserves the local functional core, the neutral Executor and Service interfaces, Endpoint admission, original resource affinity and the independent foreign Binding. The additional responsibilities are authenticated authority resolution, bounded inter-node ownership and delivery, and any explicitly selected placement and recovery coordination.

This future profile must preserve [the foundational refinement](../20261219/foundations.md): operation-bound admission, independent lifetime domains, representation and lifecycle-specific guarantees. A proposed capability is not qualification.
