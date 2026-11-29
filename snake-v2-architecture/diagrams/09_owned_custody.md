# 09 — Owned containment and durable custody

[Diagram atlas](README.md) · [Architecture](../README.md) · [D-09](../decisions.md#d-09-owned-custody-requires-positive-containment-and-exclusive-authority) · [Interfaces](../interfaces.md)

## 1. Custody and execution authority

Owned execution grants the host exclusive authority over a specific operating-system containment and its launch intent. Session authority grants permission to execute operations against an authenticated guest. These authorities are independent: a lease does not grant operating-system control, and a launch receipt does not establish protocol readiness.

| Authority | Owner | Responsibility |
| --- | --- | --- |
| Desired topology | Host application | Declare owned workloads, attached endpoints, providers and recovery stores. |
| Custody | Lifecycle | Retain original launch identity, reconcile obligations, establish exclusive authority and authorize reclamation. |
| Containment | Lifecycle provider | Persist launch intent, control and inspect the exact containment, establish positive absence. |
| Channel and peer identity | Binding | Authenticate the guest, establish session and verify launch-bound proof for owned execution. |
| Readiness and admission | Endpoint | Combine current custody, peer, protocol, capability and lifecycle facts before admitting work. |
| Foreign resources | Guest | Own execution, objects, managed activity and logical cleanup. |

```mermaid
flowchart TB
    H[Host topology] --> Mode{Ownership mode}
    Mode -->|Owned| L[Lifecycle custodian]
    L --> S[Durable recovery store]
    L --> P[Containment provider]
    P --> U[Controlled launch and containment]
    U --> G[Owned guest]
    L --> E[Owned Endpoint]
    E --> B[Binding]
    B <-->|Authenticated session and launch proof| G
    P -. verified receipt .-> L
    Mode -->|Attached| A[Attached Endpoint]
    A --> AB[Binding]
    AB <-->|Authenticated session| AG[Externally operated guest]
    O[External operator] -. operating system authority .-> AG
```

The attached profile has no Lifecycle custody and does not reclaim the external process. It may withdraw execution eligibility and abandon its session under the normal session contract. The owned profile requires both exclusive custody and a positive launch-to-peer relationship throughout its eligible lifetime.

## 2. Systemd containment profile

The skeleton owned provider uses the Systemd system manager (254 or later) and unified cgroup v2. Each launch is identified by an immutable intent and an original service unit and control group. The workload account, executable and resource limits are explicit configuration. The deployment supplies a private recovery directory, manager access, the required controller permissions, and the provider's bounded command and filesystem operations.

The containment guarantee covers the assigned cgroup subtree, including controlled descendants. It is not an adversarial sandbox for foreign code able to escape that boundary. No PID-only fallback provides an equivalent guarantee. Provider inspection establishes the original unit and containment identity rather than relying on process names, port availability or a process-exit notification.

```mermaid
flowchart TB
    L[Lifecycle] --> M[Systemd system manager]
    M --> U[Original service unit]
    U --> C[Original cgroup subtree]
    C --> G[Guest process]
    C --> D[Controlled descendants]
    M --> I[Unit and pending job inspection]
    C --> J[Containment population inspection]
    I --> A{Original identity and absence established?}
    J --> A
    A -->|Yes| R[Positive reclamation evidence]
    A -->|No or unknown| O[Retain custody obligation]
```

Containment and readiness are valid only under the configured provider and deployment trust assumptions. Credential isolation, controlled descendants, pending manager jobs and original containment identity are part of that contract.

## 3. Persistent launch intent

The recovery store contains immutable launch intents. It is an operational record of outstanding custody obligations, not a desired topology file, execution ledger or guest resource table. A record remains authoritative until its original containment is positively absent and the obligation has been durably retired.

### Record contract

`snakepit.systemd.intent/1` is a bounded, uncompressed, safe ETF map with string field names. The identity algorithm is `etf-sha256/1`. The selected profile uses the following closed record shape:

| Fields | Meaning |
| --- | --- |
| `format`, `identity_algorithm` | Record schema and containment identity algorithm. |
| `manager_domain` | Original manager domain (`system`). |
| `store_namespace`, `id` | Custody namespace and unique launch intent ID. |
| `unit`, `control_group`, `cgroup_root` | Original resolved containment identity and inspection root. |
| `launch_proof_ref` | Nonsecret credential identifier (`snakepit-launch-proof`). |
| `user`, `command` | Explicit workload account and absolute executable argv. |
| `working_directory`, `environment_file` | Explicit optional workload inputs. |
| `stop_timeout_ms`, `memory_max_bytes`, `max_tasks` | Stop budget and resource limits. |

The unit identity derives from the SHA-256 digest of deterministic ETF of the original `{store_namespace, id}`. The resolved unit and containment path are retained in the record; a compatible reader preserves them rather than substituting names derived from current configuration. Record size is bounded at 1,048,576 bytes; the reader rejects compressed ETF, invalid shapes and unsupported formats. Store namespace, record identity and containment aliases must be checked under exclusive authority. Credential bytes are never persisted in intent records.

### Publication order

```mermaid
sequenceDiagram
    participant L as Lifecycle
    participant S as Recovery store
    participant M as Systemd manager
    L->>L: Validate authority, inputs and capacity
    L->>L: Allocate original intent and containment identity
    L->>S: Create private same-filesystem staged record
    L->>S: Write complete record and synchronize file
    L->>S: Atomically publish final name without overwrite
    L->>S: Synchronize recovery directory
    alt Durable intent established
        L->>M: Launch exact recorded containment
        M-->>L: Launch reply or uncertainty
        L->>M: Inspect original unit, jobs and containment
        M-->>L: Verified receipt or unresolved obligation
    else Publication failed or uncertain
        L->>L: Do not launch; reconcile store
    end
```

A staged record is not an active final intent. A matching final record may be recognized under its original authority; a conflicting record is not overwritten. The provider must establish final publication durability before issuing launch. Failure to obtain the launch reply does not authorize another launch: the original obligation must first be reconciled.

## 4. Launch-bound peer authentication

Owned readiness depends on proof that the authenticated executing peer is the workload in the recorded containment. Lifecycle provisions a fresh launch secret only to that workload. The Systemd profile uses a private ephemeral credential source and `LoadCredential=snakepit-launch-proof:<private source>`. The secret is not an argument, ordinary shared client token or durable record field. Its lifetime is bounded to launch and authorized claim establishment.

```mermaid
sequenceDiagram
    participant L as Lifecycle
    participant M as Systemd manager
    participant E as Endpoint
    participant B as Binding
    participant G as Guest channel
    L->>M: Launch recorded intent with fresh credential
    M->>G: Deliver workload-private credential
    M-->>L: Containment receipt
    L->>L: Verify original containment and authority
    L->>E: Authorized receipt and claim secret
    E->>B: Connect owned profile
    B->>G: Authenticated Hello with launch challenge
    G-->>B: Worker, incarnation, session, capabilities and proof
    B->>B: Verify current claim and launch proof
    B-->>E: Verified fenced peer identity
    E->>L: Correlate verified peer to original receipt
    alt Current custody and matching peer established
        L-->>E: Authorized claim
        L->>L: Clear launch secret when no longer needed
        E->>E: Evaluate readiness and requirements
    else Invalid proof or custody mismatch
        E->>E: Withdraw admission
        L->>L: Retain original custody obligation
    end
```

The owned Hello proof authenticates this ordered tuple:

```text
launch_challenge, worker_id, incarnation_id, session_id
```

Each field is UTF-8 encoded with an unsigned 32-bit big-endian byte-length prefix. The guest returns lowercase hexadecimal HMAC-SHA256 of the concatenated fields under the launch secret. The binding validates the proof against the current claim, expected peer and compatible session. Lifecycle correlates that verified identity with its original containment receipt. Ordinary TLS/token authentication remains independently required by the selected channel profile.

A reused credential, worker name, address match, stale proof or unrelated authenticated peer cannot establish owned readiness. A changed or lost binding withdraws eligibility; it does not erase custody. Credential handling and diagnostics preserve confidentiality, including command lines, status, recovery records and telemetry.

## 5. Recovery, withdrawal and reclamation

The custodian reconciles every declared recovery store before admitting owned workers, even when the desired owned-worker list is empty. Inventory is read-only; reconciliation performs only actions authorized by current exclusive custody over original recorded identities. A record whose format, identity or authority cannot be established remains an unresolved obligation.

```mermaid
stateDiagram-v2
    [*] --> IntentDurable
    IntentDurable --> LaunchUncertain: launch submitted
    IntentDurable --> Reclaiming: recover abandoned intent
    LaunchUncertain --> Contained: verified containment receipt
    LaunchUncertain --> Unresolved: identity or launch uncertain
    Contained --> Ready: authenticated launch proof and readiness
    Contained --> Reclaiming: authorized withdrawal
    Ready --> Draining: planned withdrawal
    Ready --> Unresolved: involuntary loss or authority failure
    Draining --> Reclaiming: admitted work and scope policy settled
    Draining --> Unresolved: drain cannot establish safety
    Unresolved --> Reclaiming: current exclusive authority and valid original intent
    Reclaiming --> Absent: no pending launch and positive containment absence
    Reclaiming --> Unresolved: stop uncertain or authority lost
    Absent --> Retired: durable record retirement
    Retired --> [*]
```

The states describe custody, not invocation settlement or finalizer success. On planned withdrawal, Endpoint stops new admission and applies the configured drain and scope policy. On unresolved execution, publication or cleanup, the session is retired under the [lifetime contracts](../evolution-contracts.md); custody remains until physical reclamation is established.

```mermaid
sequenceDiagram
    participant E as Endpoint
    participant L as Lifecycle
    participant M as Systemd manager
    participant S as Recovery store
    E->>E: Withdraw admission and fence affected routes
    E->>L: Authorized retirement or unresolved incarnation
    L->>S: Resolve original durable intent
    L->>L: Verify current exclusive authority
    L->>M: Inspect original containment and pending jobs
    L->>M: Stop or reclaim exact containment as needed
    M-->>L: Inspection and stop evidence
    L->>M: Establish positive absence and no pending launch
    alt Absence and authority established
        L->>S: Retire original record and synchronize directory
        L-->>E: Physical reclamation established
    else Any unresolved fact
        L->>L: Preserve obligation; no unsafe reuse or mutation
        L-->>E: Unavailable
    end
```

A timeout, disconnected session, local supervisor exit, missing launch response or failed lookup is not evidence of absence. Loss of custody authority prevents unilateral reclamation; it is not permission to kill. Only positively resolved records may be retired to bound the active inventory. Physical reclamation cannot establish successful Python finalization or rollback of external effects.

## 6. Failure and compatibility contracts

| Condition | Required behavior |
| --- | --- |
| Interrupted intent publication | No launch until durable final record is established; reconcile staged and final records distinctly. |
| Uncertain manager launch | Retain original intent and inspect original identity; no duplicate launch on missing response. |
| Mismatched peer or launch proof | No owned readiness; retain custody over the actual controlled containment. |
| Involuntary session or controller loss | Withdraw eligibility and preserve incarnation safety and custody facts independently. |
| Authority lost during recovery | Stop unilateral action; retain the unresolved record. |
| Unknown format, corruption or unsafe path | Preserve the obligation and block unsafe mutation. |
| Compatible record reader | Preserve original identities and record semantics independently of product release number. |
| Positive absence, no pending launch and current authority | Retire record durably; report reclamation separately from logical cleanup. |

The skeleton uses verified replacement after unresolved uncertainty. Clean incarnation retention requires the positive handoff conditions in [resource publication and recovery](08_publication_and_recovery.md). Concurrent controllers, live-handle migration and unverified record conversion are outside this profile. Future authority placement and transfer use the [distributed execution contract](../future/05-distributed-execution.md); additional recovery and compatibility profiles preserve the original custody obligations.
