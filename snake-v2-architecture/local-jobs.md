# Single-host durable jobs

## Decision under review

**Required behavior.** An acknowledged job remains discoverable after a BEAM restart. A surviving worker can finish it and publish its result while the host is down. If the worker dies after a possible side effect and before recording the outcome, recovery reports `unknown` and never silently replays the job.

**Proposed mechanism.** The skeleton demonstrates one trusted Linux worker and its BEAM clients sharing a SQLite database on a local filesystem. This decision belongs to the [Full jobs profile](full-system.md) and is outside the [first Lite build](initial-build.md). SQLite, direct guest writes, and a shared filesystem are choices to review together. The recovery guarantees above are the criteria for evaluating alternatives.

The prototype demonstrates asynchronous jobs on a trusted Linux host. The acceptance boundary is the commit of a SQLite row. A client can die immediately afterward and recover the retained ID by looking up its original submission key. After dispatch, a surviving interpreter finishes the original attempt and commits the copied value or error directly. Loss of a dispatched interpreter before that commit leaves the effects unknown.

## Release identity at claim

A durable job is an explicit asynchronous submission with a stable ID. Ordinary FFI calls use direct or pooled workers, with sessions and affinity for live objects. Release pinning applies to queued durable submissions.

The host records the required workload release as part of acceptance. The same submission key with a different release is a conflict. The deployment supplies its worker with the corresponding immutable release ID, covering the application code, Python dependencies and any model artifacts whose versions affect the operation. The host is responsible for assigning distinct IDs when those inputs change. A process restart can retain the same release ID and gets a fresh incarnation ID.

The storage owner checks exact release equality in the atomic transition from queued to running. A mismatched worker skips the job and can claim later matching work. Status exposes the required release. The original deadline continues to run. Any store implementation can enforce this rule.

The greenfield SQLite prototype uses schema version 4. Open a new store or recover a current-format store. Reject other schemas. Store the correlation projection alongside the job and return it in status. An identical submission retains the original IDs.

## Ownership and cost

| Fact | Authority | Recovery evidence |
|---|---|---|
| Submission, immutable input, absolute deadline, cancellation intent | Snakepit composition, local SQLite transaction | Committed row in the configured private store |
| Physical admission and warm Python state | One independent, serial guest per directory | Exclusive lifetime flock on the directory and random incarnation recorded with each claim |
| Possible dispatch | Guest updates queued to running before foreign code | The job has one separately identified attempt. A replacement holding the lock marks old running and cancel-requested attempts unknown. |
| Result | Executing guest conditionally commits against ID, state and incarnation | Terminal transaction with strict copied value or bounded semantic error |
| Process and descendants | Service manager | Dedicated persistent Linux unit, control-group teardown, bounded restart and configured resource limits |
| Scoped handles, cursors, stream consumers, callbacks | Existing synchronous endpoints and their owners | Outside the durable value contract |

SQLite is the local protocol between these processes. A single result commit serves as both publication and durable receipt. Multiple host clients can submit concurrently. Each opens a short-lived connection. The guest polls the bounded queue while idle and runs outside any database transaction. One directory selects one explicitly deployed environment. Independent stores provide parallel interpreters. Queued durable jobs never enter the synchronous pool queue.

The frozen Core value representation validates input and output. Bridge lowers Python arguments through its ordinary lowering function and executes through the ordinary semantic guest. The jobs table constrains legal state transitions. SQLite, clocks, random IDs, filesystem locks, process termination and scheduling belong to the effectful owners. Core, Compiler, Pool and the synchronous wire protocol gain zero job-specific responsibilities. The composition gains one native SQLite dependency; the worker uses Python's standard library SQLite and flock.

## Operations

1. Create a mode-0700 directory on a persistent local filesystem with functioning file locks and fsync. The host and the service run under the same trusted account. Write access grants the ability to submit trusted Python operations and read every result. Use a separate store per trust boundary. Keep the directory and database at stable paths and never swap or restore them under a live worker.
2. Call `Snakepit.Jobs.open(directory)` to initialize the schema. Configure the service manager to run the configured interpreter with `-m snakebridge_channel.jobs /absolute/store --release-id RELEASE` at boot. Use the assembled guest distribution or the owning apps’ `priv/python` directories. Set `Restart=on-failure`, `KillMode=control-group`, memory and task limits. The independent service lifetime lets accepted work continue during BEAM shutdown. An enabled persistent unit also restarts the worker after reboot.
3. Call `SnakeBridge.submit(store, key, release_id, module, member, args, kwargs, budget_ms)` or `Snakepit.submit(store, key, release_id, operation, budget_ms)`. Identical submissions return the stored ID. A changed release, operation or budget yields a conflict. Save the key before submitting. If the reply is lost, call `Snakepit.Jobs.lookup(store, key)` to obtain `{:ok, job_id}` with a read alone. A successful read returning `{:error, :job_not_found}` means the store currently retains no row for that key. A concurrent submission may still commit, and pruning removes earlier records. Storage errors propagate separately. Caller death detaches the waiter.
4. Use `Snakepit.status(store, id)`, `Snakepit.result(store, id)` and `Snakepit.cancel(store, id)`. Queued cancellation is terminal. Running cancellation records intent and allows a known result to win. The process timer bounds trusted native calls. On hard timeout Systemd replaces the interpreter and unfinished effects become unknown. Applications needing resumable effects must supply their own transactional checkpoint.
5. Bound storage at 1,024 records per store including terminals. The caller supplies one budget of 1–86,400,000 ms covering waiting and execution. A persisted UTC deadline requires a correctly maintained host clock. Coordinate maintenance with `Snakepit.Jobs.prune/1` to remove terminal records at least seven days old. Pruning also ends key deduplication. Full stores reject additional jobs. Store loss destroys the recovery authority.

## Host integration with a transactional outbox

Suppose creating invoice 73 also requires a Python pricing job. In the same host database transaction, insert the invoice and an outbox entry for its pricing request. A rollback discards both. Give the entry a unique submission key such as `invoice-73/price/1`, the target store identity, approved workload release, copied operation and budget. Save the actual pricing inputs so a later invoice edit or application deployment cannot change the pending request.

After commit, a host dispatcher reads the entry and submits the saved request to its original store. On acceptance it records the job ID and marks the entry delivered in one host transaction. Delivered means Snakepit accepted the job. The application can track execution separately through status and result.

If the dispatcher restarts with an entry still pending, it can submit the identical request again while the store guarantees key retention. Concurrent dispatchers converge on the same job ID. A submission conflict requires investigation. Bound automatic resubmission by the guaranteed retention window, measured conservatively from the earliest possible submission. After that window, use read-only lookup: a hit recovers the ID, while a miss leaves prior acceptance uncertain and requires application reconciliation before another submission. The host owns the outbox and its dispatcher. This pattern works with the existing job API.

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
| BEAM or registry dies during Python | Worker retains its incarnation, active attempt and interpreter state. Any trusted client can reopen the same store. |
| Guest dies after claim, including after an external effect | Exclusive successor marks the original ID unknown. No automatic replay. |
| Result committed before client reads | Identical result remains available until retention expires. |
| Cancellation races with terminal commit | SQLite orders both. A running cancellation alone never frees capacity. |
| Storage refuses a write | Failed acceptance has no acknowledgement. Failed terminal commit leaves the original claim for reconciliation. |
| Host reboot | Persistent queued and terminal rows survive subject to filesystem guarantees. A new worker settles interrupted claims as unknown. |

## Consumer scope

At DSPex commit `f82e937`, `lib/dspex.ex` constructs `dspy.LM` and `dspy.Predict` and configures interpreter-local state. These calls require explicit synchronous context, object scope and affinity when migrated. For durable prediction, expose a single Python entry point that owns model setup and returns copied prediction data. A warm interpreter may cache the model across jobs; a fresh incarnation must initialize its own model. The old context-free facade and bang functions require downstream migration. Pull cursors remain session-local. Host callbacks and push streaming require their own capability and backpressure tests. No migration claim follows from the presence of a wrapper or a documentation example.

The release gate runs the same recovery fixture against a detached mixed consumer. See [qualification](qualification.md).

## Admission boundary

The schema-4 SQLite prototype is trusted-dynamic only. Contract-bound operations (`Operation.ref` non-nil) refuse before acceptance; the guest also refuses referenced durable work. A future DurableIntent carries the operation, requirements, submission key, durable policy identity and explicit submission/dispatch/both approval timing. Fresh dispatch attempts and applicable reauthorization must preserve existing recovery and unknown-outcome guarantees. No live grants are serialized. See [foundations](20261219/foundations.md#4-lifecycle-and-requirements).
