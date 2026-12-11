# 0880 · Starting, stopping and replacing a source in one BEAM

The paired product has three different owners. Supervision owns process lifetime. ProfileGate owns live authority. SQLite owns the order of committed changes. A process monitor can say that a source died. Only the journal can say whether its last batch committed.

Today `Jarvis.start_link/1` starts `Jarvis.Runtime`, whose GenServer holds the store and starts a Task.Supervisor. Menu Nook's `NookDesktop.JarvisHost.Supervisor` starts Diagnostics, Registry, Jarvis, Checkout, Session and Activity in order under `rest_for_one`. That arrangement lets existing callers use the runtime PID as both address and writer. The v4 facade handle instead identifies an instance supervisor. Preserve this distinction through every call. [v4 supervision](0640_supervision_and_state_machines.md) · [Caller establishment](0710_contract_catalogue.md)

## Start with a closed gate, then register

These steps resolve the two startup descriptions in 0640 and 0710. They fit the existing target tree without adding a coordinator.

1. The private supervisor starts ProfileOwner, NativeControl, the Jarvis instance, HostSessions, SourceSupervisor and SourceManager **as siblings in the order given in 0640**. The private supervisor is the sole starter of the Jarvis instance. ProfileOwner owns the exclusive lock, boot capability and profile/guard checks. NativeControl starts in stop/status mode. Each child's init can finish while all later children are absent.
2. At the Jarvis child start step the trusted host start function obtains the owner PID and boot material from the already-started ProfileOwner using the private instance identity. Pass the material directly to the gate bootstrap. Keep it out of child IDs, registered names, durable rows, diagnostics and crash reports. Bootstrap validates the store and guard. Gate installs its disarmed generation. The instance can return a PID while host registration is pending. Its only public response at this point is bounded status.
3. Each host principal announces readiness to ProfileOwner after it can handle messages. SourceManager can announce ready with zero open sources. ProfileOwner reconciles readiness regardless of arrival order, resolves the intended gate and principals for this boot, and is the actual caller of `register_host`. Gate verifies its caller and consumes the boot capability once, then monitors the registered local PIDs. Return a registration acknowledgement bound to the current gate generation. Registration permits pairing and configuration under the rules of 0710. Native consent and an explicit arm handshake are still required before observation.
4. Never block a child init on a later child's announcement. In particular, do not synchronously enumerate the parent supervisor's children from a child it is starting. A queued readiness message can be handled after init returns. A missing principal yields “disarmed / registration pending”. A changed principal invalidates the old registration and handles. Re-register with the current monitored PIDs using a fresh challenge from the current gate to ProfileOwner. A replacement ProfileOwner gets a new boot and private subtree. The generic desktop status remains available during private recovery.
5. Bind each resource lookup to the instance. The caller entering `open_source` must be the PID named in the manager's one-use delegation. The host session proxy entering `command/query` must present the originating actor binding. A facade helper must preserve this identity at the first call that validates authority. A task receiving a copied opaque handle cannot impersonate either caller. A task that executes authorized work receives a bounded delegation or frozen work identity. It binds its own dynamic Repo and uses its instance's Oban. Follow the two-instance counterexample in [0730](0730_async_feature_testing.md).

## Arm requires two acknowledgements

The J4 handshake in 0620 commits the host's ready state before native confirmation. The 0640 profile diagram describes effective readiness after confirmation. Treat the stored ready row as one prerequisite. Expose effective readiness only when the stored gate generation, live registered host, current scope policy and live native armed acknowledgement all match. The host preparation and native launch request must refer to the same unlocked session and pending interaction. Browser pairing controls private views independently. On its own, any one of these observations is insufficient.

| Host evidence | Current native evidence | Effective state |
|---|---|---|
| Disarmed, or pending request without durable ready | Disarmed or arming | Closed. Allow only the scoped setup/status and saved-read exceptions of 0710. |
| Ready for the candidate epoch | Arming or confirmation reply missing | Closed. Within the original window the same interaction may retry idempotent confirmation. Expiry, pause or mismatch cancels it and initiates durable disarm. |
| Ready and current host registration | Authenticated armed reply for the matching boots and epoch | Gate may issue the first source delegation. Each read still requires its own grant. |
| Ready left on disk after a crash | Any reply from an older boot or registration | Closed. On startup Gate advances the persisted gate epoch and disarms. Require fresh consent. |

Test loss of the last reply and native pause between ready commit and confirmation. Assert zero source opens through both intervals. In 0620's control grammar the positive-integer rule applies to the exchange sequence and actual armed epoch. The specified zero sentinel in hello/poll is valid in the request's epoch argument.

## Define exactly when stop takes effect

| Boundary | Ordering point | What a timeout or restart means |
|---|---|---|
| Native acquisition and presentation | Local stop invalidates the native epoch and clears the private source and card at the tray, independently of a working BEAM, Repo or model. | Lost communication takes the existing watchdog path. Only a new deliberate arm can reopen that boundary. |
| Host ticket issuance, volatile apply and disclosure | Gate processes the stop or principal loss, closes its live epoch, invalidates grants to release, and clears volatile contexts/views. Order a final release to the authenticated owner against that same gate state. | A copied ticket, precomputed query, queued notification or task return cannot release a fresh private view after the gate closed. Bytes already handed to an authorized recipient before closure have been delivered. |
| Durable admission/settlement | A short immediate transaction checks the stored fence and performs the final CAS as part of the commit. A pause/restriction commits its epoch transition under the same writer serialization. | The DB can contain a previously authorized transaction ordered before the durable fence even when its reply is lost. Persistent pause is acknowledged only after its required durable steps. A transaction ordered after the fence rolls back its writes. |
| External model or effect | Recheck current operation, purpose, destination and grant before issue. On stop cancel or quarantine the physical operation. Settlement and later disclosure each have their own current-fence check. | A dead worker does not prove a backend stopped. Quarantine an unknown capacity slot until the physical operation is reconciled. An uncertain issued effect requires observed outcome or owner review. |

There can be time between native stop, host observation of stop, and SQLite commit of disarm. Name which boundary acknowledged a stop. Suppress new private display when the local view closes. A DB writer that already held a valid finalization permit may win the writer order before durable disarm. Withhold any resulting old-epoch reply on the closed path. During a restrictive change the purge includes all preceding commits. Do not report persistent pause or verified cleanup while persistence is pending. This specifies the in-flight case left implicit by the single “pause” arrows in 0820. It assumes neither simultaneous cross-process stop nor cancellation on GenServer call timeout.

## Close the same-stream handover race

Profile gate and scope epochs can both stay constant when source PID A is replaced by PID B. The revised stream table carries both a checkpoint and a current-owner serial. A check in Gate followed by a later DB transaction leaves room for stale writes. Cursor CAS alone cannot discriminate A's delayed seq 1 from B's legitimate seq 1.

Use the column already in the 0650 `stream` creation, and keep the volatile generation in each issued lease. The stored value is a counter. All usable capabilities, PIDs and tickets remain in Gate.

```sql
writer_generation INTEGER NOT NULL DEFAULT 0 CHECK(writer_generation >= 0)
```

On issuing a retained lease, reserve the stream in Gate and invalidate its previous tickets. Allow one unresolved reservation write per stream. Increment its writer epoch under a short transaction checking the profile, store and scope fence and expected previous serial. Publish the lease only after commit, while the same open request, PID and gate generation are still current. Carry the epoch in the server-side ticket. Gate stays responsive to stop while this write is pending. If the caller dies, abandon publication and settle the pending write before granting the next owner. On close or owner loss invalidate live tickets immediately and serialize a conditional invalidation of that writer epoch. A late close for A can only advance A's serial. B can receive its newer lease once its own reservation commits. On an unknown commit, resolve the stored serial and reservation state while the stream is closed. At int64 exhaustion leave the retained lane closed and report a controlled fault.

The admission path obtains a one-use finalization permit for the current caller, batch, ticket and monotonic deadline. After acquiring the SQLite writer lock, recheck the deadline, stream serial and all durable fences inside the transaction before applying the batch. The stream update predicates on `writer_generation` and expected `next_seq`. A zero-row update rolls back the *whole* batch. Exact-ACK reconstruction also requires current stream authority, and rechecks before release. A call timeout conveys an unknown outcome. Recover through the committed checkpoint and the exact replay rule in 0870. The same handover applies to repair streams independently. Live-only streams use a generation-scoped in-memory apply at their owner and create no durable stream row.

Keep page bodies out of Gate's mailbox. Submit a bounded descriptor and checked identity there. The source retains at most one outstanding credited page per lease and passes the admitted body on the data path. Bound total credited bytes and active leases by the configured instance intake budget before granting additional credit. Retain only small IDs in worker queues or wakeups. Coalesce post-commit wakes by scope and recover them through the durable discovery cursor. A failed telemetry consumer or a busy writer must leave the native stop path available. Mark withheld or lost intervals when a non-replayable source exhausts credit. Raising mailbox limits would conceal that loss.

## Small deterministic cases before load tests

| Arrange and interleave using explicit barriers | Observe through the facade and actual journal |
|---|---|
| Start the private tree with SourceManager readiness withheld. Release it after status returns. | Startup returns disarmed. Zero source opens before registration and arm. One registration succeeds even if readiness was delivered twice. |
| Hold A before its final transaction. Replace it with B at the same checkpoint and let B's registration commit. Release A. | A receives stale authority and creates zero rows. B admits seq 1 once. A's subsequent DOWN cannot revoke B. |
| Commit A's batch and suppress its reply, then replace A. | B opens at the advanced frontier. An authorized exact retry finds the same artifact. Total fresh admissions equal one across both owners. |
| Hold a writer lock. Pause at native, observe Gate closure, then release the writer. Also run the opposite DB commit order. | Local stop/status still works. No stale release. After durable disarm no old-epoch admission or result can commit. A preceding committed receipt remains explainable on authorized recovery. |
| Pause after query snapshot or model issue, before final owner release. Kill the compute subtree in a separate run. | Old output stays hidden. Compute loss degrades inference while permitted original admission remains available. A late result cannot move the current head. |
| Restart Gate while SourceManager survives, then restart SourceManager with its dynamic children surviving. | Each old delegation expires. Re-register against the new gate, retire old source PIDs, re-arm as required and reopen at the committed frontier. No duplicate current source. |

Synchronize these cases at explicit calls, transaction boundaries, monitors and acknowledgements. Assert durable counts and public results after settlement. Use the existing allowlisted trace for failure attribution. The native watchdog deadline, real process termination and sustained SQLite contention have separate selected Windows checks. [State transitions](0640_supervision_and_state_machines.md) · [Async test boundaries](0730_async_feature_testing.md) · [Diagnostics](0740_instrumentation_and_debugging.md)
