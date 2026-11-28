I’ve produced the two greenfield skeletons and one reconciled architectural design docset.

**One requested acceptance condition remains unmet:** this environment has no Erlang, Elixir or Mix, so I could not verify native compilation, execute Blitz/Weld, or run the downstream BEAM consumer. The deliverables mark those checks as blocked. They also keep production effects explicitly unavailable instead of presenting placeholder execution as working functionality.

## Deliverables

| File | Contents |
|---|---|
| [snakepit_rebuild_skeleton.zip](https://chatgpt.com/library?file_id=libfile_0b1a8ac83a948191b73bdedfd3e66d7a&account_id=ee913be8-7518-44d7-b4aa-3f2fac799ab7) | Complete source skeleton: root Blitz/Weld project, product Mix project, typed contracts, pure admission and stream models, supervision, canonical Python SDK, protobuf envelope, tests and interoperability probes. |
| [snakebridge_rebuild_skeleton.zip](https://chatgpt.com/library?file_id=libfile_91c29f1069c8819191d9ea658fe6b431&account_id=ee913be8-7518-44d7-b4aa-3f2fac799ab7) | Complete source skeleton: root Blitz/Weld project, product Mix project, typed semantic IR, frontend contract, planner/emitter, dynamic API, Python guest resource kernel and tests. |
| [snake_architecture_design.zip](https://chatgpt.com/library?file_id=libfile_9094754994008191b369bd3a62aa2d1e&account_id=ee913be8-7518-44d7-b4aa-3f2fac799ab7) | Overview, boundary and ownership design, execution contracts, compiler/resource semantics, requirements dispositions, audit falsification matrix, decision rationale, module map, review records and verification harness. |

Start with the overview in README.md[README.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/README.md). The detailed evidence and limitations are in 07_validation.md[07_validation.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/07_validation.md).

Extract the archives together so that `snakepit/`, `snakebridge/` and `design/` are siblings.

## The architecture I selected

### Four source Mix projects, two published products

Each repository has exactly two authoritative Mix projects:

- A **tooling-only root** containing Blitz and Weld.
- One ordinary product under **`apps/snakepit`** or **`apps/snakebridge`**.

The intended published artifacts remain **`snakepit` and `snakebridge`**. Each initial Weld manifest selects one flat product and preserves its existing OTP application identity.

SnakeBridge depends on Snakepit once. It does **not** embed another Snakepit copy. The common execution contract and guest value SDK belong to Snakepit, including the cross-language fixtures.

This avoids introducing a third contract package, separate transport packages, or a compiler release train before there is an independent consumer that benefits from them. It also acknowledges the cost of this choice: a compiler-only Bridge consumer still installs the Bridge/Pit dependency closure, even though it starts no foreign runtime. That cost is a documented extraction trigger, rather than something hidden by the diagram.

The four architectural views are explicit:

| View | Selected boundary |
|---|---|
| **Logical** | Execution ownership and neutral values in Snakepit; language meaning and binding compilation in SnakeBridge. |
| **Source/dependency** | One product project per repository, with a single downward Bridge → Pit dependency. |
| **Runtime/supervision** | Host-owned Runtime; per-pool ownership and recovery domains; no Bridge supervisor or session/ref manager. |
| **Deployment** | One initial BEAM application composing both products and its local guest services. Distributed meanings are preserved, while remote execution remains unsupported. |

Weld changes the packaging and qualification context. It does not create a state owner, erase a dependency, or change the lifetime of a handle. The reasoning and dependency costs are detailed in 01_boundaries.md[01_boundaries.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/01_boundaries.md).

### One pool authority, with external lifetime separated from scheduling

The host explicitly supervises `Snakepit.Runtime`. Neither product has an application callback that starts pools or Python. SnakeBridge has **no mandatory owner processes**.

Within each pool:

- The **coordinator** owns one pure model containing admission, pending requests, strict-scope binding, attempts and capacity.
- The **custodian** owns external launch and reclamation obligations.
- The **worker** owns communication with one immutable guest incarnation.
- Bounded supervised tasks perform effects that must not block the coordinator.

The custodian survives ordinary coordinator/worker/task cohort resets. If the custodian fails, its dependent cohort resets and replacement capacity remains behind reconciliation. A cohort failure changes that pool’s epoch and invalidates its scopes. Other pools remain independent.

Temporary workers are replaced only after the ownership protocol authorizes replacement. A supervisor restart policy cannot silently recreate foreign state under the same logical name.

This removes several competing authorities present in the historical proposals: a separate session manager, a second worker-load ledger, a ref owner, and independent cleanup machinery are not required.

## The central guarantee: uncertainty never becomes free capacity

The runtime distinguishes three outcomes:

| Outcome | Meaning |
|---|---|
| **Rejected** | Execution was refused before dispatch. |
| **Completed** | A matching guest receipt confirms a result or application exception. |
| **Unknown** | Execution may have occurred, but its outcome cannot be established. |

A timeout, lost channel, caller cancellation or failed operation task after dispatch does not prove that guest work stopped. gRPC itself does not generally interrupt arbitrary application work on cancellation; cooperation from the handler is needed. [gRPC](https://grpc.io/docs/guides/cancellation/?utm_source=chatgpt.com)

For the initial serial profile, I chose a deliberately conservative rule:

**Uncertain dispatched work irreversibly retires its worker.**

That means:

- The caller can receive an unknown outcome promptly.
- The worker remains unavailable.
- Every scope bound to that incarnation becomes invalid.
- Late results cannot rehabilitate the worker.
- Physical capacity is released only after exact absence evidence.
- A replacement receives a fresh generation.
- The runtime never transparently replays an uncertain operation.

This loses warm objects on that worker, which can be expensive. It also eliminates a large amount of cancellation/reuse/rebinding machinery and makes the safety argument much easier to assess. Retirement protects subsequent execution; it does not undo a file write, remote API call or other earlier side effect.

The full ownership, deadline, close, recovery and resource-bound semantics are in 02_runtime.md[02_runtime.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/02_runtime.md).

### Scope and handle identity are explicit

A strict scope belongs to its creator. Its first actual admission binds it to one worker incarnation. Passing the scope or a Bridge context to another PID does not transfer authority.

Handles carry the full authority, pool, epoch, slot/generation, scope and resource identity. Those identifiers are inert data. They are neither authentication credentials nor transferable ownership.

Scope close retains a cleanup obligation until the guest acknowledges the exact cleanup or the worker is verified absent. A cleanup task being started is not success. A stale acknowledgment cannot affect a replacement scope or worker.

I also added a small **asynchronous owner contract**. A long-lived scope owner needs to remain responsive between submission and waiting; spawning a different PID would violate owner-only scope semantics. `start_request/2` and `await/1` therefore use a local Ticket containing the owner, reply alias, request identity, epoch and original deadline. It adds no per-request process. The Ticket is explicitly nonportable and excluded from the wire value algebra. Its effectful path remains unavailable in the skeleton.

## SnakeBridge owns semantics, without duplicating runtime ownership

### A rich IR and one binding plan

The compiler retains:

- Qualified symbol identity and provenance.
- Independent signature alternatives.
- Parameter/default knowledge.
- Typed scalar, sequence, map, record, union, opaque and callable facts.
- Effects, resources and asynchronous semantics.
- Versioned language extensions.
- Explicit unknown information.

Python-specific parameter kinds and descriptor rules remain in the Python frontend. The scheduler never interprets Python signatures or kwargs.

A single selected plan determines the emitted functions and expected exports. Disjoint overloads remain alternatives; the compiler does not invent a longest signature or substitute a displayed Python default into a call.

### One explicit generated call shape

Initial generated wrappers use:

```elixir
binding(context, positional_list, literal_kwargs_map)
```

Dynamic and generated calls lower through the same operation contract.

This is an intentional greenfield API decision. It keeps every legal Python keyword representable, keeps runtime controls separate, preserves omission, and avoids a second arity-expansion algorithm in the verifier. Signature-shaped convenience overloads are deferred while the IR preserves the information needed to assess them later.

### Compilation has no hidden runtime startup

Normal Mix compilation does not invoke Python, provision environments, start pools or publish generated files.

Planning and emission are pure. Observation is explicit. Publication has a settled design—immutable generations, complete validation and atomic reader selection—but `publish/2` returns `:publication_unavailable` in the skeleton. A partial writer would misrepresent the required reader/crash semantics.

### Guest resources commit transactionally

The Python adapter owns one bounded object table. New result handles are provisional until the **complete actual reply** passes validation. Failure rolls back new registrations and preserves existing handles.

All nested handles are preflighted before materializing containers or invoking descriptor/hash behavior. Cursor ownership is stricter than ordinary object aliases:

- One live cursor has one owning scope.
- Re-export within that scope reuses its token.
- Another scope cannot acquire a second independent token for the same cursor.
- Exhaustion, error and close have explicit finalization semantics.
- Failed finalization retains an obligation.

These details are specified in 04_bridge.md[04_bridge.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/04_bridge.md).

## The initial production profile is intentionally narrow

The selected finished production composition is:

- External, serial **CPython**.
- **gRPC** over a private Unix-domain socket.
- One host-initiated bidirectional channel.
- Copied bounded values and opaque scoped handles.
- **Linux systemd/cgroup-v2** lifetime ownership.
- Durable, per-launch intent records.

The OS choice is consequential. It uses an existing service manager to establish containment before execution and provide an authority that survives BEAM failure. Cgroup population and termination facilities supply relevant mechanics, while systemd dependencies can tie a guest service to the host service’s lifetime. Actual configuration and absence evidence still require qualification. [The Linux Kernel documentation](https://www.kernel.org/doc/html/v6.13/admin-guide/cgroup-v2.html?utm_source=chatgpt.com)

A bare Port, process group, parent-death signal or Python watchdog does not receive the same descendant-cessation guarantee by assumption.

This profile is **declared and closed**, not implemented. Other operating systems, standalone unmanaged execution, attached services and NIF interpreters require separately qualified lifetime profiles. There is no silent fallback with weaker guarantees.

The design also considered existing Execution Plane functionality. It does not import that broader dependency/authority stack speculatively or build a competing general-purpose execution platform. A qualifying existing provider can replace the one lifecycle adapter; it must not become a second launcher/reaper around the same guest.

## What was actually verified

The final combined run produced the following evidence:

| Check | Result |
|---|---|
| Snakepit Python value SDK | **5 tests passed**, including 11 valid and 11 invalid shared vectors. |
| SnakeBridge Python guest semantics | **15 tests passed** against the actual sibling Snakepit SDK. |
| Language × communication probes | **Passed** for Python and JavaScript over both framed stdio and loopback TCP. |
| Static dependency/module/package-input checks | **Passed.** |
| Snakepit ExUnit | **25 cases authored; unrun.** |
| SnakeBridge ExUnit | **6 cases authored; unrun.** |
| Native Elixir compilation and Blitz | **Blocked by missing toolchain.** |
| Actual Weld artifacts and downstream BEAM consumer | **Blocked.** |
| Production gRPC, durable OS custody, callbacks/stream routing and atomic publication | **Explicitly unimplemented.** |

The probe matrix uses real child processes and connections. It exercises values, large integers, guest errors, unsupported versions, capacity rejection, exact route/scope fencing, release and restart. It does **not** establish production gRPC behavior, BEAM scheduling, or descendant containment.

The independent review also found and corrected defects in the new skeletons: missing mandatory dialect matching, duplicate-submit reply correlation, owner death during close, diagnostic bounds, stream handle fencing, premature cursor-result registration, and cross-scope cursor ownership. The executed Python regressions and the unrun Elixir regressions are distinguished in the evidence.

The verification harness returns an incomplete status deliberately: **4 passed gates, 13 blocked gates and 1 unimplemented production gate**. Automatic approval review rejected the Elixir download because sandbox approval is disabled, while ordinary package-host access was blocked. I have not treated those gates as passing.

## Literature reconciliation and review priorities

All **160 original historical files** have archive-qualified review records, with their hashes checked against the uploaded ZIP members. The coverage also records the supplemental research, tool guides, Med precedents and latest source-tree inspection. It distinguishes full literature review, assisted review, targeted code inspection and mechanical inventory.

The requirements register accounts for retained, reinterpreted, deferred and rejected proposals. It does not inherit historical package counts, retrofit plans, distributed registries or claimed test successes as requirements.

For your critique, the most consequential decisions are:

1. **The narrow Linux service lifecycle profile**—stronger ownership evidence, with a real deployment constraint.
2. **Whole-worker retirement after uncertain execution**—simpler failure semantics, with possible loss of expensive warm state.
3. **One product project and artifact per repository**—lower coordination cost, while compiler-only consumers retain the runtime dependency closure.
4. **Owner-only explicit scopes and local asynchronous tickets**—clear authority without implicit sharing.
5. **Uniform generated `/3` bindings**—argument fidelity and one export truth, with native positional sugar deferred.

Those tradeoffs are recorded in 08_decisions.md[08_decisions.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/08_decisions.md), and 09_code_map.md[09_code_map.md](sandbox:/workspace/scratch/351f5c54aabf/deliverables/design/09_code_map.md) explains why every declared module exists.
