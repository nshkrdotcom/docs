# 09 — Owned containment and durable custody

[Architecture index](../README.md) · [D-09](../decisions.md#d-09-owned-custody-requires-positive-containment-and-exclusive-authority) · [Lifetime contracts](../evolution-contracts.md)

## 1. Authority boundaries

Owned execution combines two independent proofs: exclusive authority over an original containment identity and authenticated possession of a credential delivered only to the corresponding launch. Neither a worker name nor a shared client token is sufficient. The initial provider targets the Systemd system manager (254+), unified cgroup v2, a supported account and sufficient manager/controller permissions. The qualified deployment establishes isolation of the credential and controlled descendants. Attachment uses only session authority.

```mermaid
flowchart TB
    Host[Host-declared topology and store] --> L[Lifecycle custodian]
    L --> S[Exclusive recovery directory]
    L --> M[Systemd manager]
    M --> U[Original unit and cgroup]
    L --> Secret[Fresh ephemeral launch credential]
    Secret --> U
    U --> G[Executing Python guest]
    L --> E[Owned Endpoint]
    E --> B[gRPC Session]
    B <-->|Authenticated Hello and launch proof| G
    B --> V{Peer matches verified launch?}
    M -. containment receipt .-> V
    V -->|yes| R[Protocol readiness; warmup if required]
    V -->|no| Q[Unavailable; retain custody obligation]
```

Lifecycle retains the receipt and makes the fresh launch proof available to the connecting Endpoint while eligible. The Systemd profile uses `LoadCredential=snakepit-launch-proof:<ephemeral path>` with a private source under `/dev/shm`. The guest returns HMAC-SHA256 over the length-prefixed UTF-8 claim nonce, worker ID, incarnation ID and session ID. The binding verifies proof before accepting owned Hello; Lifecycle correlates the verified identity to the receipt. Clear secret material when no longer required. Persist only the nonsecret reference; redact argv, records, status and traces. This proof is additive to transport authentication, not a substitute for it.

## 2. Durable intent publication and launch

```mermaid
sequenceDiagram
    participant L as Lifecycle
    participant S as Recovery store
    participant M as Systemd manager
    participant E as Endpoint
    L->>S: Validate exclusive authority and original identity
    L->>S: Create private same-filesystem pending record
    L->>S: Write complete versioned intent and sync file
    L->>S: Atomic non-overwriting publication
    L->>S: Sync containing directory
    alt Durable publication confirmed
        L->>M: Launch recorded unit and credential
        M-->>L: Receipt or uncertain launch reply
        L->>M: Inspect exact unit, jobs and containment
        M-->>L: Positive evidence or unresolved obligation
        L->>E: Authorized receipt and launch proof only if verified
    else Failed or uncertain publication
        L->>L: No launch; reconcile record state
    end
```

`snakepit.systemd.intent/1` records the schema, provider, `etf-sha256/1` identity algorithm, manager domain, store namespace, unique intent ID, original unit/control group/root, nonsecret proof reference and immutable workload intent (account, command, working directory, environment file and resource limits as needed). Bounded safe ETF decoding rejects compressed, malformed and unknown records. The recorded original identity, not current desired configuration or a recomputed name, is authoritative. Publication uses a synced private pending file, atomic no-clobber final name and directory sync on a qualified filesystem. Never launch if final publication durability is uncertain.

## 3. Recovery and retirement

```mermaid
stateDiagram-v2
    [*] --> IntentDurable
    IntentDurable --> LaunchUncertain: launch accepted or reply lost
    LaunchUncertain --> Contained: positive receipt and identity inspection
    LaunchUncertain --> Unresolved: evidence insufficient
    Contained --> Ready: authenticated launch-to-peer proof
    Ready --> Draining: planned withdrawal
    Ready --> Unresolved: involuntary loss or authority failure
    Draining --> Reclaiming: admitted work and scope policy settled
    Reclaiming --> Absent: no pending launch and positive absence
    Reclaiming --> Unresolved: failed or uncertain stop
    Unresolved --> Reclaiming: authorized recovery of original intent
    Absent --> Retired: durable record retirement
    Retired --> [*]
```

The custodian reconciles every declared store before admitting owned workers, even if the desired worker list is empty. Inventory is read-only. Missing launch reply, unit lookup error, supervisor exit, stopped local task or elapsed timeout is not positive absence. Current exclusive authority and absence of pending manager jobs precede reclamation and retirement. A lost authority check withdraws admission; it never authorizes a kill. Unknown versions, corruption, unsafe paths and aliases preserve the obligation and block unsafe mutation. Resolved records alone can be retired to bound the active store.

## 4. Failure and compatibility table

| Event | Required treatment |
| --- | --- |
| Crash before durable final publication | No launch; reconcile pending files separately from final records. |
| Lost manager launch reply | Inspect original intent; do not allocate another launch until positive resolution. |
| Peer mismatch or stale launch proof | No readiness; retain obligation for actual controlled containment. |
| Authority loss during reclaim | Stop unilateral action; preserve record for authorized recovery. |
| Compatible host release reads record | Preserve original manager and containment identities; apply supported reader semantics. |
| Unsupported record version | Preserve bytes and fail closed; explicit qualified migration only. |
| Positive destruction and no pending launch | Retire durably under exclusive authority; do not claim logical finalizer success. |

A compatible release may drain and replace a member while others serve. A clean retained incarnation requires the full [handoff contract](08_publication_and_recovery.md). Record format compatibility is not concurrent controller authority or transparent live-handle migration.
