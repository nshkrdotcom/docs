# Full system · from a local library to distributed execution

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-43–49 · Foundation freeze](foundation-freeze.md)** · Full reuses canonical library packages. Concurrent scheduling counts reserved lane capacity through cessation. Unresolved custody blocks only its affected recovery domain.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)

[Architecture home](README.md) · [First Direct build](initial-build.md) · [Product vision](vision.md) · [Detailed diagrams](diagrams/README.md)

**The goal is to integrate a library once and reuse its documented calls across deployments.** An application can begin with one owned process, later borrow capacity from a pool and eventually route the same operation to another machine. The host changes how it acquires a context. Each deployment must still satisfy the operation's ownership, isolation and failure requirements.

The [current build](initial-build.md) keeps authority in one BEAM VM and runs guests locally or through an authenticated native agent. The design below extends placement to execution authorities, pools and durable work. Each extension requires its own qualification.

Keep the [execution boundaries](boundaries.md) and [native ownership rules](native-rust.md) intact when adding profiles.

The [current source](current-state.md) already separates pinned clients from explicit fixed-member scheduling and Linked from Local/Remote Independent custody. The broader managed pool, portable authority placement, retained-service adoption and distributed scheduling below are design targets. The attached `Worker.Endpoint` and named Runtime are separate from `Worker.Guest`; not every composition shown is implemented end to end. Attached gRPC and Jobs are future standalone projects, not active execution profiles.

## Three independent decisions

| Decision | Selected by the host | Authority |
|---|---|---|
| Where a call is admitted | Pinned local endpoint, managed selector or remote authority | The current execution owner |
| Where the guest runs | Local or remote process provider, or an explicitly supported embedded engine | The configured workload owner |
| How guest calls travel | Standard streams, TLS or a negotiated gRPC binding | The bound guest session |

A remote execution authority can run its guest locally. A local authority can control a guest on another host without placing an Elixir runtime there. Both hops may be remote. The same generated wrapper and semantic arguments apply in each case. Linked execution is local to its original VM. Recoverable external workloads require independent ownership and a trusted recovery record.

The [development consumer](initial-build.md#choose-custody) implements a local controller with either local custody or a native agent. Remote authority routing and distributed scheduling are separate design targets.

## Routing and admission

Use a fixed owner and static placement by default. Resolve a selector to candidates, authenticate the chosen peer, then verify its authority identity and epoch. PA1 carries authority operations. PG2 carries selected guest operations. Each hop has its own identity and authorization. An address, route hint or successful connection alone cannot authorize work.

Forward only the remaining duration. Each receiver takes the minimum of the supplied budget, local cap and carrier deadline, then starts its own monotonic clock. Subtract elapsed time before forwarding again. A caller deadline freezes the local observation even if a distant effect can still finish. No comparison of monotonic timestamps across machines is valid.

Recheck the principal, release, capabilities, scope, domain, capacity and deadline at the owner. Discovery and eligibility are advisory. A reservation, when offered, is consumed atomically once for the exact attempt and epoch. The pinned path admits locally without a reservation round trip.

## Sessions and recovery

Copied calls can use an authenticated principal without opening a remote owner session. For retained resources, bind the principal and original owner to an owner ID, session ID, authority epoch, generation and fence. Deduplicate the open nonce only for that principal on the live authority. The local proxy monitors the original caller. A remote observation uses bounded revisioned snapshots with at most one outstanding poll per subscription. Signal gaps when coalescing.

Owner leases default to 30 seconds with renewal at one third of the term. Guest leases have a separate sequence and clock. Only verified linked local standard streams can use PG2 without a lease. Retained independent custody still requires a guest lease. Expiry fences new operations and initiates cleanup. It cannot settle earlier work.

Managed startup records intent before acquisition. After restart, reconcile that intent against the same external owner before allocating another workload. Restoring access to a survivor does not restore a lost execution authority, retired resource domain or expired owner grant. Continuity requires explicit support, the same authenticated owner, a live session and an atomic fence advance.

| Observation | Required decision |
|---|---|
| Route lost before any possible handoff | Reject with the known cause. Re-resolve within budget if appropriate. |
| Reply lost after possible handoff | Freeze unknown and retain the attempt and capacity debt. Query settlement by original identity. |
| Partition, missed heartbeat or expired lease | Stop new admissions on the affected binding. Keep unresolved effects and resources charged. |
| Owner restart | Issue a fresh authority epoch. Reject old grants and distinguish unavailable resources from proven retired ones. |
| Desired replacement | Require positive retirement or an independently enforced ordered fence at the affected resource and independently available capacity. Random epochs only distinguish identities. |

## Managed pool

The current Full facade requires explicit `pool: false` for the pinned local path; `pool: true` is rejected. Fixed-member pooling is composed explicitly with `Snakepit.Pool.start_link(members: ready_descriptors)` using independently started endpoints. The future managed pool design starts with one serial operation per endpoint, FIFO waiting, round-robin among eligible workers, 128 requests and 16 MiB of admitted queue data, and 16 requests per owner. Preserve progress and stop capacity. Selection cannot transfer scope ownership or retire outstanding debt. Use the [Direct executor contract](20261219/direct.md) for every selected endpoint.

## Where to find the design in source

The source map links responsibilities in [Snakepit](https://github.com/nshkrdotcom/snakepit) and [SnakeBridge](https://github.com/nshkrdotcom/snakebridge) to the intended system. The last column includes work still to implement and qualify.

| Responsibility | Source anchor | Full destination |
|---|---|---|
| Dependency acquisition and generation | Bridge `tools/snakebridge_env`, `tools/snakebridge_observer`, `core/snakebridge_compiler` | Reproducible per-target environments, reviewed recipes, language frontends, semantic upgrade reports, generated packages and docs |
| Language semantics | Bridge `core/snakebridge_runtime`, language handlers, Python guest and `native/crates` | Approved ABI adapters, native dispatch, scoped resources and independent guest releases |
| Application composition | Bridge `apps/snakebridge`, Pit `core/snakepit` (Direct/Worker) and `core/snakepit_runtime` (named composition) | Canonical packages, explicit host supervision, direct and service contexts, operator APIs and optional job submission |
| Portable contracts | Pit `core/snakepit_core` | One minimum `invoke/3` contract, exact operation pairs, pure eligibility rules, evidence, grants and outcomes. Placement, reservation, stream, transfer and durable intent shapes still need execution machinery. |
| Worker and transport | Pit `core/snakepit`, `extensions/snakepit_grpc`, `extensions/snakepit_sub`, `extensions/snakepit_sub_ind` | Shared endpoint, revocation, session fences, independent binding adapters and custody providers. Sub can evolve without changing guest semantics. |
| Capacity and lifecycle | Pit `core/snakepit_pool`, `core/snakepit_runtime`, and Independent adapter `Snakepit.Managed.Intent` | Admission queues, affinity, quotas, drain, warmup, replacement and reconciliation with verified physical cleanup |
| Durable execution | Future standalone Pit `Snakepit.Jobs` (copied-value prototype, outside active QC); proposed Bridge submission surface | Replace assumptions of the local dynamic-call prototype with explicit contract-bound acceptance, claim and recovery semantics |
| Distributed execution | Pit Core placement and authority identities plus [distributed design](future/05-distributed-execution.md) | Future authenticated routing, owner sessions, authority transfer and durable coordination. No cluster runtime is implied by these fields. |

## Grow language coverage without growing a transport per language

A frontend records what it can prove about a library. A reviewed plan drives the Elixir API, native exports, documentation, exclusions and artifact manifest. A language runtime maps native values, errors and resource lifetimes onto the selected execution profile. Snakepit sees the approved operation and its requirements. Keep library-specific behavior in a reviewed facade when the original API cannot cross the boundary safely.

| Language family | Intended expansion and first hard boundary |
|---|---|
| Rust | Extend owned records to reviewed generics, native resource handles and async work. A Rustler NIF is a separate executor with explicit VM fault, scheduler, memory and cancellation approval. |
| Python | Extend module generation to typed receivers, descriptors, iterators, context managers and model workflows. Require receiver identity, scope and teardown evidence before generating a live-object API. |
| C and C++ | Start with a reviewed C-compatible facade. Specify ABI version, allocation and destruction, buffer lifetime, thread affinity and exception translation. Keep uncertain native code in a process. |
| Go and Zig | Consider a generated guest or explicit exported ABI. Resolve Go runtime and cancellation ownership, Zig allocator and error-union semantics, and concrete build targets. |
| JavaScript and TypeScript | Resolve runtime exports alongside declarations. Specify promise settlement, event-loop ownership, cancellation and bounded serialization. |

Beyond Rust and Python these are candidates. Add a frontend when multiple real integrations can reuse it. Before declaring support, take a second library and an upstream upgrade through generation, deployment and cleanup. Compare bespoke glue, review time and maintenance against a hand-built integration. See [ecosystem qualification](qualification.md#x--ecosystem-scale-and-integration-economics).

## Expand execution one guarantee at a time

### 1. Services and pools

A Full host resolves a service to a compatible direct worker, attached service, pool or custom selector. Filter hard requirements first. Then consider locality, queue depth, warm state, tenant limits, device capacity and affinity. Bound the queue and the caller's total wait. Reserve capacity once per attempt and release it against evidence that the slot is actually reusable. A timed-out caller cannot prove that a GPU operation stopped.

A binding owns protocol, framing and codec. Use socket, gRPC or stdio where the guest implements that profile. The pool uses a shared catalog membership index. Endpoint updates carry a catalog ID, and the selected endpoint resolves the native route. An OTP Port has its own owner. A one-shot CLI may execute as soon as it spawns. Signal delivery is a lifecycle action. A NIF shares the VM fault domain. Each exposes only the guarantees it can uphold. See [execution](20261219/execution.md) and [workers and services](future/01-environment-workers-and-services.md).

### 2. Recovery and durable work

| Event | Required behavior |
|---|---|
| Sub Direct owner dies | Revoke and confirm cleanup. A replacement gets a fresh identity. |
| Managed controller restarts | Reconcile recorded intent against the actual workload under exclusive authority. Default to reclaim. Future Sub Independent adoption requires a durable anchor, old-controller fencing, fresh authentication and a new epoch. |
| An attached service disconnects | Invalidate the affected session. The application has no implied right to kill the external process. |
| Host dies after accepting a durable job | Recover by submission key and job ID. Preserve the approved release, operation pair, deadline and attempt history. Permit an authorized survivor to publish the result. |
| Worker disappears after possible effects | Record an unknown outcome. Never turn an ambiguous dispatch into an automatic retry. |

A surviving workload cannot by itself establish durable acceptance. [Jobs](local-jobs.md) records acceptance and fences runner settlement separately. A lost caller can query the original job by submission key.

### 3. Resources, streams and large data

Keep bounded copied values on the ordinary call path. Pin live resources to their owning domain and define release, invalidation and bounded materialization. For continuous feeds specify credits, sequence numbers, loss reporting, cancellation and terminal cleanup. Callbacks and concurrent guest execution need explicit reentrancy and deadlock rules.

For an image, audio buffer or tensor, prefer doing the pipeline inside its owner. To move bulk data, negotiate locality, format, byte limits, synchronization, access and release. A local token cannot be forwarded as a portable pointer. Menu Nook owns collection policy and revocation. Glim can own Windows observation semantics while Jarvis remains decoupled. See [additional profiles](future/04-conditional-extension-profiles.md).

### 4. Distributed computing

```mermaid
sequenceDiagram
    participant A as BEAM A · caller
    participant B as BEAM B · execution authority
    participant G as Guest · local or remote to B
    A->>B: Authenticated request, operation pair, trace, remaining budget
    B->>B: Validate epoch, policy, ownership and capacity
    B->>G: Dispatch one fenced attempt
    G-->>B: Correlated result or semantic error
    B-->>A: Settle attempt within caller budget
```

A remote guest can already sit behind one local authority in the design. Distributed execution adds a second BEAM that can own admission. Route to the current authority, authenticate each hop, reduce remaining budgets and reject stale epochs. Keep workflow trace, request, attempt, reservation, job and session identities distinct. Keep local PIDs, monotonic clock readings, credentials and stop handles out of portable requests.

If the link fails after possible dispatch, report uncertainty. Moving authority requires excluding the former writer before issuing grants. A new location cannot inherit live handles by name. Distributed jobs additionally need durable acceptance and a single authoritative claim and result history. Define partition behavior and recovery before enabling them. See [distributed execution](future/05-distributed-execution.md).

## Operating and shipping the result

- **Operate** with explicit configuration, bounded diagnostics, redacted traces, queue and capacity metrics, status, drain and rolling replacement. Preserve enough identity to reconstruct an attempt without recording secrets or user payloads. See [operations](future/03-operations.md).
- **Package** source and native artifacts with separate provenance, target compatibility, licenses, locks, signatures and upgrade review. Keep one canonical owner per shared OTP app, module and asset when Direct and Full coexist. Apply the [canonical package gate](foundation-freeze.md).
- **Qualify** each advertised combination against [observable behavior](qualification.md). Expand from the local matrix to real pool contention, recovery after process and host loss, resource and stream faults, then partitions and authority transfer. A feature earns its own evidence before becoming selectable.
