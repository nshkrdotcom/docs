# Full system · from a local library to distributed execution

**[D-43–49 · Foundation freeze](foundation-freeze.md)** · Full reuses canonical library packages. Concurrent scheduling counts reserved lane capacity through cessation. Unresolved custody blocks only its affected recovery domain.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)

[Architecture home](README.md) · [First Lite build](initial-build.md) · [Product vision](vision.md) · [Detailed diagrams](diagrams/README.md)

**The goal is to integrate a library once and reuse its documented calls across deployments.** An application can begin with one owned process, later borrow capacity from a pool and eventually route the same operation to another machine. The host changes how it acquires a context. Each deployment must still satisfy the operation's ownership, isolation and failure requirements.

This is the destination for RFC 002. The [first build](initial-build.md) covers one local BEAM with independently managed guests. The map below distinguishes existing source locations from contracts and proposed extensions. None of the diagrams imply runtime qualification.

Keep the [execution boundaries](boundaries.md) and [native ownership rules](native-rust.md) intact when adding profiles.

## Three decisions a consumer makes independently

| Decision | Choices | Example |
|---|---|---|
| Which functions should I generate? | Preferred exports or full inventory review | Generate a small model API and record exclusions. |
| Who selects an executor? | Lite pins an explicit instance. Full can resolve a service, select a worker or use a pool. | Generate the same preferred API for an application with 20 workers. |
| What guarantees does this operation need? | Copied call, scoped resource, stream, durable job or an approved combination | Send a prediction to any eligible worker. Keep a live model object with its owner. |

Full generation can run on Lite. A Full host can use a direct executor. Changing a unary function into a durable submission or stream requires an explicit client API and a new lifecycle contract.

## One call through the system

```mermaid
flowchart TB
    SDK["Generated Elixir call + explicit context"] --> RT["Bridge Runtime · bounded semantic input"]
    RT --> C["Pit Core · operation, requirements, correlation"]
    C --> L["Lite · pinned client"]
    C --> F["Full · service resolver"]
    C --> E["Explicit executor · service or embedded"]
    F --> P["Optional pool · eligibility and reservation"]
    F --> R["Future remote BEAM authority"]
    R --> P
    F --> W["Authority · catalog, principal and final admission"]
    L --> W
    P --> W
    W --> B["Concrete dispatch to selected binding"]
    B --> G["Guest · dispatch and resource owner"]
    O["Custody provider · Sub or managed service"] -. owned process only .-> G
```

For example, a batch application acquires a Full context for a named inference service. The pool selects a warm worker with the required model release and reserves its capacity. The endpoint rechecks the actual request, current authority, trusted deployment and host grant before dispatch. Calls using a returned live object stay with the resource owner. A new independent prediction may use a different worker. Losing the original worker invalidates its live objects.

## Where to find the design in source

Follow the RFC 002 branches in [Snakepit](https://github.com/nshkrdotcom/snakepit/tree/rfc/002-v2-architecture) and [SnakeBridge](https://github.com/nshkrdotcom/snakebridge/tree/rfc/002-v2-architecture). The middle column identifies today's skeleton. The right column is work to deliver and qualify.

| Responsibility | Source anchor | Full destination |
|---|---|---|
| Dependency acquisition and generation | Bridge `tools/snakebridge_env`, `tools/snakebridge_observer`, `core/snakebridge_compiler` | Reproducible per-target environments, reviewed recipes, language frontends, semantic upgrade reports, generated packages and docs |
| Language semantics | Bridge `core/snakebridge_runtime`, `core/snakebridge_channel`, Python guest and `native/rust/crates` | Approved ABI adapters, native dispatch, scoped resources and independent guest releases |
| Application composition | Bridge `apps/snakebridge_lite` and `apps/snakebridge`, Pit `core/snakepit_lite` and `core/snakepit` | Separate Mix roots, explicit host supervision, direct and service contexts, operator APIs and optional job submission |
| Portable contracts | Pit `core/snakepit_core` | One minimum `invoke/3` contract, exact operation pairs, pure eligibility rules, evidence, grants and outcomes. Placement, reservation, stream, transfer and durable intent shapes still need execution machinery. |
| Worker and transport | Pit `core/snakepit_worker`, `extensions/snakepit_grpc` and `extensions/snakepit_sub` | Shared endpoint, revocation, session fences, independent binding adapters and custody providers. Sub can evolve without changing guest semantics. |
| Capacity and lifecycle | Pit `core/snakepit_pool` and `core/snakepit_managed` | Admission queues, affinity, quotas, drain, warmup, replacement and reconciliation with verified physical cleanup |
| Durable execution | Pit `Snakepit.Jobs` and Bridge submission surface | Replace assumptions of the local dynamic-call prototype with explicit contract-bound acceptance, claim and recovery semantics |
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

An independently surviving process alone provides no durable acceptance record. The [single-host SQLite prototype](local-jobs.md) explores one storage choice. Its trusted-worker writes and shared filesystem assumptions need review before a production decision. See [custody evolution](20261219/custody.md).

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
- **Package** source and native artifacts with separate provenance, target compatibility, licenses, locks, signatures and upgrade review. Keep one canonical owner per shared OTP app, module and asset when Lite and Full coexist. Apply the [canonical package gate](foundation-freeze.md).
- **Qualify** each advertised combination against [observable behavior](qualification.md). Expand from the local matrix to real pool contention, recovery after process and host loss, resource and stream faults, then partitions and authority transfer. A feature earns its own evidence before becoming selectable.
