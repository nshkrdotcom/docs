# Single-host durable jobs

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


## Current source boundary

The future `extensions/snakepit_jobs` Mix project is excluded from active dependencies, shared tests and Blitz QC. It retains its own standalone tests and implements a private single-host copied-value SQLite queue (`jobs_v2`), with `open`, `submit`, `lookup`, `status`, `result`, `cancel` and `prune` entry points. `submit_intent/2` for principal-bound `DurableIntent` explicitly defers. The schema-5 intent, runner/claim, policy and outbox protocol below is the intended richer design, not a claim that the current generated stack supplies it or that an installed durable job service exists. See [current source](current-state.md).

## Acceptance and recovery

Jobs provides durable acceptance separately from synchronous invocation. The store commits the intent, unique submission key, capacity charge and receipt revision together before acknowledging. A trusted runner claims with an exact fence and attempt, then executes outside the transaction. Settlement compares job, runner, claim fence and attempt. A lost settlement reply requires lookup of the same job. Runner expiry alone cannot justify another attempt.

Use a private durable local store with atomic transactions, bounded revisions and explicit retention. Refuse timed dispatch when clock validity is unknown. Keep nonterminal records and unresolved debt. Prune terminal records only after guaranteed retention, and report observation gaps. A memory store cannot promise durable acceptance.

In this future design, the `snakepit_jobs` application owns the store and the runner contract. The guest receives an authorized operation and returns a correlated result. It never opens the database. A surviving runner can finish during a caller outage. Survival of the guest alone cannot guarantee terminal publication during a runtime outage.

## Store and runner

Use a private local SQLite database with WAL, FULL synchronization and qualified filesystem durability. Schema 5 identifies the store, its epoch and its checked revision. Reject an incompatible store, mixed writers and revision overflow. Use signed 64-bit timestamps and revisions in SQLite and canonical decimal strings for unsigned wire counters.

| Record | Authority and bounds |
|---|---|
| Store metadata | Immutable store ID, schema, epoch and checked revision. Never reuse an epoch after data loss. |
| Job | Unique job ID and unique store, principal and submission key. Persist canonical intent, digest, original correlation, release, policy, expiration, receipt revision, state, claim and bounded terminal outcome. |
| Runner | Trusted registration binds runner identity and generation to a store-issued fence. A new registration cannot silently inherit a claim. |
| Observation | Key by job and revision. Retain bounded sanitized evidence and expose gaps after pruning. |

Index queued work by state, release, acceptance time and job ID. Select only an eligible approved release within its original deadline. Check policy at the declared approval points. Use transactional compare-and-set for claim, cancellation, settlement and pruning. A running cancellation preserves the charge. A terminal commit sets the guaranteed retention window without shortening an existing guarantee.

## Durable job identity

Derive `principal_scope` at authenticated ingress. Compute SHA-256 over the concatenation below using the canonical metadata bytes and the exact raw tail.

```text
ASCII("pit-job-intent-v5") | 0x00 | u32be(metadata byte count) | RFC 8785 metadata | raw tail
```

The canonical object contains exactly `principal_scope`, `store_id`, `submission_key`, `operation`, `release_id`, `requirements`, `policy_id`, `approval_timing` and original `budget_ms`. Use validated tagged values, explicit nulls and canonical offsets. Exclude the claimed digest, request ID, trace and remaining claim budget. Recompute at the store. The same store, principal and submission key with the same digest returns the original receipt and correlation. A different digest conflicts.

See the [wire intent and receipts](contracts/pit-jobs.schema.json).

## Host integration with a transactional outbox

Suppose creating invoice 73 also requires a Python pricing job. In the same host database transaction, insert the invoice and an outbox entry for its pricing request. A rollback discards both. Give the entry a unique submission key such as `invoice-73/price/1`, the target store identity, approved workload release, copied operation and budget. Save the actual pricing inputs so a later invoice edit or application deployment cannot change the pending request.

After commit, a host dispatcher reads the entry and submits the saved request to its original store. On acceptance it records the job ID and marks the entry delivered in one host transaction. Delivered means Snakepit accepted the job. The application can track execution separately through status and result.

If the dispatcher restarts with an entry still pending, it can submit the identical request again while the store guarantees key retention. Concurrent dispatchers converge on the same job ID. A submission conflict requires investigation. Bound automatic resubmission by the guaranteed retention window, measured conservatively from the earliest possible submission. After that window, use read-only lookup: a hit recovers the ID, while a miss leaves prior acceptance uncertain and requires application reconciliation before another submission. The host owns the outbox and its dispatcher. This pattern is the target durable job integration; qualify it against an actual supported submission/retention contract before relying on it.

### Research candidate for hosts using Oban

An application already using Oban with its Ecto repository could use
`Oban.insert/3` in the same `Ecto.Multi` as its business write. The inserted
dispatch job carries the immutable request, release, store identity, key and
earliest possible submission time. Oban can dispatch that row after commit.
The worker records the accepted Snakepit ID in the host database before
acknowledging delivery. On restart it can recover an accepted ID by lookup.
Bound resubmission by the original key retention deadline even if Oban still
has retries available. A later lookup miss goes to host reconciliation.

Evaluate the crash between acceptance and saving the ID, rollback of the host
transaction, and recovery after key expiry. This integration belongs to host
applications that opt into durable submissions. [Oban transactional insertion](https://hexdocs.pm/oban/Oban.html#insert/3) · [Ecto.Multi](https://hexdocs.pm/ecto/Ecto.Multi.html)

## Failure matrix

| Crash boundary | Observable result after recovery |
|---|---|
| Before acceptance commit | No accepted row. Resubmission under the same key is safe. |
| Acceptance reply lost on A, client restarts on B with only the key | Lookup in the same store returns the retained job ID. Recovery issues zero new submissions and preserves the original release and state. |
| After acceptance, before claim | The original ID and queue position survive. Worker claims it or expires it. |
| J accepted for release A, then worker B starts before claim | B makes zero calls for J. A fresh A worker may claim J under its original ID before the original deadline. Otherwise J expires without dispatch. |
| BEAM or registry dies during Python | Reconcile the original runner and attempt. Only a surviving authorized runner can publish the result. |
| Guest dies after claim, including after an external effect | Exclusive successor marks the original ID unknown. No automatic replay. |
| Result committed before client reads | Identical result remains available until retention expires. |
| Cancellation races with terminal commit | SQLite orders both. A running cancellation alone never frees capacity. |
| Storage refuses a write | Failed acceptance has no acknowledgement. Failed terminal commit leaves the original claim for reconciliation. |
| Host reboot | Persistent queued and terminal rows survive subject to filesystem guarantees. Unresolved dispatch stays unknown until reconciled. |

## Consumer scope

Expose submission, read-only lookup by submission key, cancellation, status and result against an explicit store. Bridge lowers approved strict-copy operations. Scopes, live handles, executable callbacks and caller-supplied grants cannot be persisted in an intent.
