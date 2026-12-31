# Interfaces and contract identities

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-43–49 · Foundation freeze](foundation-freeze.md)** · Core.Session defines optional async service and binding ports, negotiation, exchange identity and delivery tokens. The synchronous service and unary gRPC examples below cover the serial profile.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)

[Architecture](README.md) · [Architecture contracts](decisions.md) · [Diagram atlas](diagrams/README.md)

This specification defines the data, effect and compatibility boundaries of Snakepit and SnakeBridge. The current generated Python and Rust profile uses a pinned serial Worker.Guest, PG3 over stdio or selected local IPC, and explicit Sub custody. The future standalone attached gRPC profile requires an independently supplied compatible service; remote BEAM authority is future design. Guest placement is independent of BEAM authority placement. The same neutral contracts serve direct invocation and optional pooled selection.

The [multilingual planner](20261219/generation.md) owns selection, operation contracts and coverage. Python ABI 2 specifics below apply to Python only. The Rust copied-value ABI uses typed dispatch.

## 1. Component interfaces and ownership

The [source compositions](20261219/direct.md) share a single set of contract modules. Component interfaces preserve source-level responsibilities after product projection. The independent Python guest distribution contains the semantic runtime and channel, without host tooling.

| Component | Interface and responsibility |
| --- | --- |
| Snakepit Core | Portable execution data, pure validation and settlement, Executor, Service and Binding ports |
| Snakepit Worker | Endpoint service, admission and scope routes. Managed and Sub supply distinct custody profiles |
| Snakepit Pool | Pool service, requirements-based selection, reservations and bounded queueing |
| Snakepit gRPC | Binding implementation, authenticated channel, wire encoding and leased sessions |
| Snakepit composition | Runtime, Executor implementation, symbolic local resolution and supervision |
| SnakeBridge Runtime | Context, Python and Rust values and operations, descriptor invocation and guest semantics |
| SnakeBridge Compiler | Pure observation normalization, binding plan, identity and source emission |
| SnakeBridge Env | Explicit environment specification, resolution, evidence and compatibility policy |
| SnakeBridge Observer | Observation acquisition, Build, generation task and immutable publication |
| SnakeBridge composition | Language launch preparation, handler selection and public product composition |

Snakepit owns the neutral wire SDKs and binding contracts. Bridge supplies the Python and Rust handlers and their launch preparation.

## 2. Independent contract identities

| Contract | Identifier | Interpretation |
| --- | --- | --- |
| Authority (future) | `PA1` | Proposed authenticated remote-BEAM authority exchange, control and observations |
| Attached gRPC | protocol `1`, `snakepit.body/3` | Separate attached JSON/protobuf channel; not serial PG3 |
| Serial guest | `PG3` | Typed compact binary with inline bytes, binding fences and negotiated session lifetime |
| Future capability namespace | `snakepit.future/1` | Capability description and required guarantees |
| Python operation namespace | `snakebridge.python/2` | Python semantic operations advertised by the guest |
| Native Python descriptor | integer `abi: 2` | Authority lowering and explicit reflection |
| Runtime ABI | `snakebridge.abi/2` | Semantic ABI identity in compiler and guest artifacts |
| Compiler | `snakebridge.compiler/4` | Binding planning and emission semantics |
| Plan encoding | `snakebridge.plan.etf/2` | Deterministic ETF identity encoding |
| Generation manifest | `snakebridge.generation/2` | Immutable artifact, identity and integrity record |
| Alternative Systemd intent (design) | `snakepit.systemd.intent/1` | Persistent owned-launch record format |
| Alternative Systemd identity algorithm (design) | `etf-sha256/1` | Original containment identity derivation |

Each identity governs its own boundary. Product release numbers, deployment approval, observation provenance and custody authority are independent. The initial design requires exact body and descriptor ABI compatibility and a supported custody reader. Compatible releases preserve the meaning of a contract identity and the original identities of existing custody obligations. See [wire compatibility](diagrams/10_wire_and_compatibility.md) and [lifetime and compatibility contracts](evolution-contracts.md).

## 3. Neutral execution ports

`Snakepit.Core` defines the ports; implementations perform effects. The Core portable data and reducers depend on neither service discovery, transport, OTP process topology nor Python. The same Mix app contains the explicitly effectful `Snakepit.Inbox` utility; it starts no authority service. Its portable values and pure reducers are shared by all execution profiles.

### Executor and Service

Only invoke/3 is required of a Core.Executor. A local backend selector can use a borrowed executor without a service handle, listener, worker identity or scope. Open, close and release form one optional executor group. Describe and subscription form a separate group. Resource-dependent requests must reject missing support before effects. The service column describes the stronger persistent worker and pool contract.

`Core.Executor` resolves a portable `Target` under explicit host policy. `Core.Service` operates on an effect-local service handle resolved at the owning authority. The generic Endpoint and Pool implement the Service interface; the current pinned `Worker.Guest` implements Executor directly without a Runtime resolver.

A runtime may host several named pools. To change member selection alone,
supply a pure `Pool.Policy`. To replace queuing, fairness or dispatch, register
a supervised `Core.Service` using the pool's `implementation:` option and
forward through the injected executor. A host with its own dispatcher may
address worker targets directly. Each endpoint arbitrates admission across all
callers. A scheduler forwards the original owner and remaining budget, routes
scope operations to their owning worker and preserves uncertainty after possible
dispatch. A coordinator can restart independently of the workers.

A replacement should demonstrate that a call pinned to busy worker A can wait
while an unscoped call proceeds on idle B, including when a second pool or a
direct caller is using A. This is a conformance case for third-party schedulers.

| Operation | `Core.Executor` | `Core.Service` | Result |
| --- | --- | --- | --- |
| Invoke | `invoke(target, request, opts)` | `invoke(handle, request, opts)` | Correlated `Outcome` |
| Open scope | `open_scope(target, owner_id, opts)` | `open_scope(handle, owner_id, opts)` | `{:ok, scope}` or `{:error, error}` |
| Close scope | `close_scope(target, scope, opts)` | `close_scope(handle, scope, opts)` | Correlated `Outcome` |
| Release objects | `release(target, scope, handles, opts)` | `release(handle, scope, handles, opts)` | Correlated `Outcome` |
| Describe (optional) | `describe(target, opts)` | `describe(handle)` | Eligibility snapshot or error |
| Subscribe (optional) | `subscribe(target, pid, opts)` | `subscribe(handle, pid)` | Subscription reference, source PID and snapshot, or error |
| Unsubscribe (optional) | `unsubscribe(target, ref, opts)` | `unsubscribe(handle, ref)` | `:ok` |

Resource options carry `:budget_ms`, `:trace`, `:request_id` and `:attempt_id`; the effect owner allocates omitted identities once before dispatch. Trusted `:caller` metadata preserves the original local consumer across forwarding. It is not a portable credential. A failed or unconfirmed scope creation does not publish a scope descriptor; uncertain creation is represented by `scope_open_unknown` with available operation correlation.

`Snakepit.Executor` resolves targets through the configured `Snakepit.Runtime.Ref`. Its `Target.node` support is `:local`; a non-local placement is rejected with `unsupported_placement`. An observation is advisory, not a reservation or admission decision. Pool selects eligible members and maintains local logical reservations; Endpoint performs final physical admission. Scoped operations resolve the original route rather than selecting a replacement worker.

### Binding

`Core.Binding` carries foreign execution effects. A connected binding is local to the Endpoint that owns it.

| Operation | Contract |
| --- | --- |
| `connect(config)` | Establish authenticated peer identity, compatible capabilities and any required session; return `{:ok, binding, hello}` or `{:error, error}` within the readiness budget. |
| `execute(binding, request)` | Return a matching `Outcome` or `{:error, :not_dispatched \| :possibly_dispatched, error}`. |
| `disconnect(binding)` | Request orderly close; return `:ok` or an error. Acknowledgment of close does not prove finalization or physical absence. |
| `abandon(binding)` | Withdraw a session without advertising clean handoff. Required for a session-bearing profile whose safety depends on retirement after uncertainty. |
| `connect_owned(config, launch_secret)` | Establish ordinary channel identity plus launch-bound peer proof. Required for the owned profile. |

Hello supplies worker and incarnation identity, capabilities and the binding-specific session and event-source information. A session-bearing binding reports fenced loss to its connecting owner as `{:snakepit_binding_event, binding_ref, {:session_lost, fence}}`. Only current binding observations affect admission. Connection establishment can be retried according to its contract; possible execution dispatch cannot be inferred safe to retry.

```mermaid
flowchart TD
    C["Host or Bridge Context"] --> X["Core Executor"]
    X --> R["Authority resolver"]
    R -->|Direct Service| E["Endpoint"]
    R -->|Pool Service| P["Pool"]
    P --> E
    E --> B["Core Binding"]
    B --> G["Foreign guest"]
    E -. fenced facts .-> A["Core Attempt reducer"]
    A -. effect intents .-> E
```

The [functional core](diagrams/12_functional_core.md) defines pure decisions and effect ownership. The [distributed execution profile](future/05-distributed-execution.md) extends resolution and remote ingress without serializing local service handles or adding another physical admission authority.

## 4. Portable data and execution settlement

| Contract | Fields and interpretation |
| --- | --- |
| `Target` | `authority_id`, `selector`, `node`; selector identifies a worker, pool or supported service kind. Node places the BEAM authority, not the guest. |
| `Invocation` | Exact pair and bounded semantic input before selection |
| `Operation` | Concrete namespace, name, pair and payload after lowering, or a direct nil-ref operation |
| `Admission.Access` | Attested local subject, dispatch, selected binding, catalog and deployment |
| `Definition` | Trusted adapter and release-local specification for lowering and assessment |
| `Request` | `request_id`, `attempt_id`, `operation`, `budget_ms`, `trace`, optional `scope` and `requirements`. |
| `Outcome` | `status`, request and attempt identity, trace, value or structured error, optional worker identity. |
| `Error` | Bounded code, message and structured details under the active trust profile. |
| `Eligibility` | Current fenced identity, lifecycle, transport, readiness, admission, capabilities and structural facts. |
| `Requirements` | Explicit host selection and admission predicates; not portable authorization credentials. |
| `Scope` | `authority_id`, `authority_epoch`, `domain_id`, `domain_epoch`, `id`, `owner_id`, `generation`, optional pool route. |
| `Handle` | Authority and epoch, resource domain and epoch, scope ID and generation, owner ID, object ID and kind. |
| `Trace` | Diagnostic correlation, independent of authority, request deduplication or replay policy. |

All authority-bearing data is validated at its boundary. Possession of a scope or handle is not authorization. Scope access requires current authority, resource domain epoch, scope generation and owner checks; session association is required in the worker profile. Scope and handle identities do not contain PIDs, local service handles, publication closures or absolute monotonic deadlines.

`Request.resource/4` constructs neutral resource operations. The Core default invocation budget is 5,000 ms, with a maximum of 86,400,000 ms; Bridge Context supplies its own explicit duration. A single remaining duration is consumed across resolution, queueing, dispatch and delivery. Local owners measure deadlines on their own monotonic clocks; a forwarded call does not restart the budget. See [configuration](configuration.md).

| Settlement | Meaning |
| --- | --- |
| `rejected` | Positive evidence that the operation was not dispatched. |
| `completed` | A matching terminal outcome, including a semantic error from executed work. |
| `unknown` | Non-dispatch or completion cannot be established at the observing boundary. |

`Core.Attempt.step/2` is a deterministic settlement reducer. The Endpoint supplies correlated observations and interprets effect intents. `Outcome.valid_for?/2` participates in correlation; the binding and Endpoint also enforce their own current fences. Settlement is terminal for the caller. Late evidence can inform safety and diagnostics but cannot retroactively authorize replay or resurrect a resource. Request and attempt IDs correlate effects; they are not deduplication keys.

## 5. Resource publication and session lifetime

Physical execution, guest export commitment, original-owner publication and cleanup are separate facts. Guest owns objects and staged exports. Endpoint owns local routes, attempt settlement and pending publication. Pool owns selection, reservations and forwarding, not guest objects.

`%Snakepit.Core.Publication{owner, result, confirm}` is a bounded effect-local handoff. The Endpoint binds confirmation to the operation, original owner, current session and deadline. The original API consumer resolves confirmation before exposing a usable resource result. A forwarding proxy cannot confirm on the consumer's behalf. A copied result without resources uses ordinary outcome delivery.

```mermaid
sequenceDiagram
    participant C as Original consumer
    participant E as Endpoint (via optional Pool)
    participant G as Guest
    C->>E: Operation, owner and remaining budget
    E->>G: Fenced invocation
    G->>G: Execute, stage exports and validate terminal frame
    G-->>E: Matching terminal with committed exports
    E-->>C: Owner-bound publication
    C->>E: Confirm receipt
    alt Publication resolved within current fence and deadline
        E-->>C: Confirmed resource result
    else Publication unresolved
        E->>E: Revoke routes and retire session
        E->>G: Abandon session or cease renewal
    end
```

Direct and pooled paths preserve the same identity and original consumer. Owner death, delivery-path loss, deadline expiry and uncertain confirmation trigger the same safety rule when publication cannot be resolved: withdraw admission and retire the affected session. Known physical settlement remains known. A positively rejected creation does not retire a healthy session.

The guest lease distinguishes clean voluntary close from involuntary loss or unsafe closure. `Close` acknowledges closure, not cleanup completion. Clean handoff requires positively established cessation, resolved managed resources and activities, fencing of the old session and authorized new admission. Expiry, reconnection or a new host authority epoch cannot clear an unsafe-incarnation fact. The initial design recovery policy is verified replacement after unresolved uncertainty. The [publication and recovery diagrams](diagrams/08_publication_and_recovery.md) specify the complete transitions.

## 6. Owned lifecycle and custody

Owned readiness requires matching current custody and execution identity. The linked serial Guest verifies original VM-bound Sub custody without durable recovery intent. Independent requires an exclusive persisted original launch intent before prepare, matching native custody and verified guest readiness. Attached sessions do not confer OS ownership. The separate generic owned-provider design below additionally specifies launch-bound peer proof. An attached session grants no authority over the operating system process. Lifecycle owns custody and the launch credential; Binding establishes peer proof; Endpoint owns readiness and admission.

The retained alternative Systemd provider design uses the system manager and unified cgroup v2; it is not the current Sub implementation. Its fresh launch credential is provisioned through `LoadCredential=snakepit-launch-proof:<private source>`; the durable intent contains only the nonsecret reference. The owned Hello proof is HMAC-SHA256 over the ordered UTF-8 fields `launch_challenge`, `worker_id`, `incarnation_id`, `session_id`, each prefixed by its unsigned 32-bit big-endian byte length. The proof is encoded as lowercase hexadecimal and bound to the current claim. Channel authentication and launch proof are both required. Credential isolation and the trusted containment provider are part of the deployment trust boundary.

The `snakepit.systemd.intent/1` record is an immutable, bounded, uncompressed safe ETF map with an explicit `etf-sha256/1` identity algorithm. It captures the original manager domain, store namespace, intent ID, unit, control group/root, nonsecret credential reference, account, command, working directory, environment file and resource limits. A complete durable record precedes launch. Recovery uses the original recorded identity, not current desired topology or new identity defaults. Positive absence and current exclusive authority precede durable retirement. Unknown records remain unresolved; they cannot be silently discarded or adopted.

The [owned containment and custody specification](diagrams/09_owned_custody.md) defines the provider profile, record fields, crash ordering, readiness and reclamation. The [distributed authority contract](future/05-distributed-execution.md) governs any future transfer of custody between BEAM authorities.

## 7. Wire and Python semantic ABI

The future standalone attached gRPC extension, outside active QC and dependencies, uses protocol 1 and `snakepit.body/3` JSON in its protobuf Frame, with tagged base64 bytes. It is distinct from serial PG3. The proposed unified PG3/PA1 gRPC profiles authenticate every RPC and carry complete corresponding frames with carrier overhead accounted separately. Check authority and session identity, trace and remaining budget. See the [wire specification](diagrams/10_wire_and_compatibility.md).

Python ABI 2 uses the `snakebridge.python/2` operation namespace and explicit descriptor ABI. Python values are layered over neutral tagged values; Core does not interpret Python extensions.

| Python semantic domain | Representation or rule |
| --- | --- |
| None, bool, int, text, bytes | Distinct neutral null, boolean, bounded integer, UTF-8 text and bytes. |
| Float | Finite neutral float; explicitly tagged nonfinite values. |
| List, tuple, set, frozenset | Ordered list or distinct Python extension preserving container kind. |
| Dict | `Extension("python", "dict", [[key, value], ...])`; ordered encoded pairs with Python key semantics. |
| Keyword arguments | Ordered string-key pairs; duplicates rejected. Map convenience does not preserve insertion history. |
| Omission | Absent argument, distinct from Python None. Invocation controls are Context/descriptor data, not reserved Python kwargs. |
| Opaque objects | Scoped references under explicit result policy; identity and ownership checked before use. |

`SnakeBridge.Python.dict/1` constructs the ordered dictionary representation. Unsupported extensions, cyclic copies, invalid dictionary keys, duplicate keys and exceeded bounds are explicit errors. Copied values are snapshots, not general object-graph identity preservation. `copy` permits scoped references for opaque leaves; `strict_copy` requires copied values throughout; `ref` requires a valid scope. These policies do not grant authority over a different scope.

The serial managed profile refuses identifiable awaitables, async iterables and futures, including nested supported builtin containers. A managed cursor is advanced by its explicit cursor operation and closed through its managed lifecycle; it is not an ordinary reflective receiver, nested raw argument or materialization input. If advancement occurred but export or terminal encoding fails, invalidate the cursor. Arbitrary trusted Python or native activity does not establish managed quiescence merely because a call returned. Trusted FFI and constrained named-service execution have distinct authorization policies.

Resource revocation precedes managed finalization. Finalizer failure leaves a known unresolved obligation and historical failure; an automatic later sweep cannot replay arbitrary Python finalizers. Explicit retry-safe cleanup, where supported, is operation-specific and bounded. Physical destruction establishes reclamation, not successful finalization. See [guest semantics](diagrams/07_guest_semantics_and_trust.md) and [lifetime contracts](evolution-contracts.md).

## 8. Generation, environment and deployment contracts

| Interface | Input and output contract |
| --- | --- |
| `SnakeBridge.Env.existing/2` | Explicit interpreter and environment policy to Resolution with operator-attested evidence. |
| `Env.valid_resolution?/1` | Structural validation of a supplied Resolution, without interpreter discovery. |
| `Env.Compatibility.approve/5` | Explicit host approval of deployment, authority and operation-contract compatibility under the active policy. |
| `SnakeBridge.Direct.start_link/1` | Approved profile with language, executable, exports, digest and artifact, plus optional client id. Wait for readiness before retrieving the pinned context. |
| `SnakeBridge.Observer` | Bounded observation acquisition under an explicit resolved environment. |
| `SnakeBridge.Compiler.plan/3` | Recorded observations, selection and canonical options to deterministic Plan. Pure and free of host discovery. |
| `SnakeBridge.Build.generate/4` | Explicit inputs and namespace inventory to a new immutable generation directory. |
| `SnakeBridge.Build.verify/2` | Manifest and output integrity verification under supplied expectations. |
| `SnakeBridge.Build.verify_reproducibility/4` | Offline regeneration and comparison of Plan, identity and output. |

Generated wrappers submit bounded semantic input and the exact pair. The selected host installs `__snakebridge_definitions__/0` through `SnakeBridge.Authority.catalog/3`. Python ABI 2 belongs to the native projection. Both host and guest check correspondence. Contract-bound receivers and automatic release authentication remain deferred. Dedicated local copied calls use `Core.Admission.local/4`. For dynamic authorization `Core.Admission.check/5` verifies the exact request, current authority, principal-bound access, evidence and grant.

Plan identity covers canonical bindings, semantic options and recorded input identity using the declared encoding. The generation ID derives from compiler identity, runtime ABI, plan encoding and canonical plan digest before source emission, while `interface_sha256` digests the sorted list of exact operation/interface pairs independently. The manifest records these identities, namespace, options, observation provenance and file/module/export inventory and hashes. The manifest is published last; a generation is immutable. Integrity verification, reproducibility, compiled export compatibility and authenticated provenance are different guarantees. A self-consistent unsigned manifest alone cannot establish origin.

Environment Resolution describes an explicit executable, evidence and child-only overrides; it neither discovers a fallback interpreter nor installs dependencies. Bundled and installed guest distributions preserve import isolation. Environment evidence and host approval are separate. Host admission grants bind deployment, authority (service epoch or worker fence) and operation contract. Peer capability advertisements confer no execution rights. Policy withdrawal and authority change require fresh admission evidence and grants.

The independent Python wheel/sdist contains the guest and channel. Its release metadata records canonical protobuf schema, actual descriptor and binding identities alongside body and ABI. Descriptor and RPC mapping must correspond to the canonical Pit schema. Packaging and deployment do not require Observer in the guest. The [environment and generation diagrams](diagrams/06_configuration_environment_and_generation.md), [deployment lifecycle](diagrams/11_configuration_and_deployment.md) and [qualification specification](qualification.md) define the associated artifact and release contracts.

## Asynchronous single-host interface

[Decision status](local-jobs.md) distinguishes durable acceptance from execution and settlement.

Snakepit composition exposes submit, read-only lookup by submission key, status, result and cancel against an explicit store. Bridge lowers a module call into a strict-copy operation. A durable ID belongs to that store. See the [single-host job contract](local-jobs.md).

## Ecosystem integration boundary

The [ecosystem vision](vision.md) scales the existing interfaces, not the number of core ports. A library declaration and its recorded inventory feed the reviewed plan and immutable generated artifacts; per-operation `operation_id` and `interface_id` remain independent of wrapper names, sibling exports, generation and deployment. Runtime consumes the contract, not the observation tooling. New language frontends own their semantic lowering; backends own actual execution and applicable optional facilities; the host supplies trusted evidence and grants. No common object model, runtime plugin registry, mandatory worker lifecycle or shared transfer mechanism follows from the common operation contract. See [D-16](decisions.md#d-16-industrialize-foreign-integration-without-imposing-universal-machinery) and [X qualification](qualification.md#x--ecosystem-scale-and-integration-economics).

## 9. Foundational interfaces (D-17–D-26)

[Foundations](20261219/foundations.md) defines the canonical revised contracts. `Invocation.ref` carries the pair to selection. `Operation.ref` repeats it on the concrete dispatch or is nil on direct profiles; `Requirements` contains only constraints. `Admission.check(request, authority, access, evidence, grant)` checks the exact request and matches its selected binding grant against current evidence. The grant is local policy, not wire credentials. `OperationIR` is Bridge-owned and never imported into Pit. `Surface.emit/2` consumes the reviewed plan. `Core.DataPlane` and `ExecutionProfile` are optional design shapes. Resource scope/handle fields use neutral lifetime-domain fences. The gRPC body carries the explicit ref; the frame/session worker identity does not change. See [identity and extension](20261219/foundations.md#identity-and-extension) for version labels.

## 10. Public and internal boundaries

[Implementation decisions](boundaries.md) define the public surface. `Executor.check/2` consumes host-supplied exported callback pairs. Only `invoke/3` is mandatory. The optional protocol engine contract is internal. `Surface.review/1` exposes the review ID and library reports. Consumers pass the original opaque snapshot to emission. The paired [Rust SDK](native-rust.md) owns the checked handoff to generated dispatch. Its in-memory structs have no foreign layout guarantee.
