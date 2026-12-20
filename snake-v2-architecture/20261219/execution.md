# Execution contracts

**[D-43–49 · Foundation freeze](../foundation-freeze.md)** · Dedicated local Sub Direct copied calls rely on installed catalog approval. The per-request Evidence and Grant flow below applies to dynamic authorization. Concurrent sessions use independent exchange and lane limits.


**[D-40–42 · Execution authority, late lowering and principals](../execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](../contract-ownership.md)

[Amendment](README.md) · [Existing extension constraints](../future/04-conditional-extension-profiles.md)

## Execute an operation

A generated function takes an explicit context and packages bounded semantic input in Core.Invocation. Only the selected authority lowers it to Core.Operation. The host supplies a Target and an executor. Core.Request adds one request ID, attempt ID, trace, remaining budget and optional scope. Only invoke(target, request, options) is mandatory. Return a correlated Core.Outcome. A completed semantic error differs from pre-dispatch rejection and from an unknown outcome after possible execution.

    generated call -> Bridge Runtime -> selected executor
      borrowed backend -> invoke directly
      one-shot command -> acquire through Sub per attempt -> collect evidence
      persistent guest -> direct pin or Full resolver -> endpoint -> binding
      remote API -> authenticated service adapter with its own admission
      embedded Rust -> reviewed local adapter (deferred)

Snakepit.Lite.bind and SnakeBridge.Lite.bind borrow a local backend without supervision. Full can inject the same executor. Stop has no child to reclaim for a borrowed backend. The optional deployment prepare/2 hook translates a CLI or embedded configuration to local executor options. It never grants execution authority. A host can inject an executor directly without implementing prepare. No endpoint, Hello, lease, registry or worker ID is required for a copied operation.

Each backend must prove suitability from trusted local facts and check current authorization before effects. `Requirements.satisfied?` is advisory suitability filtering; capability advertisement and availability alone confer no execution rights. Generated calls bind one `operation_id` and `interface_id` on `Invocation.ref` before selection and `Operation.ref` on concrete dispatch, and callers may require `isolation: :external`. At dispatch `Core.Admission.check(request, authority, access, evidence, grant)` compares the semantic request, current authority, attested access and concrete dispatch, trusted deployment evidence (approved pair-to-binding map and isolation) and an exact-request host grant naming the selected binding. The backend also verifies actual dispatch correspondence, scope, capacity and policy. Default contract-bound mode rejects nil-ref ordinary calls; trusted dynamic is a separate explicit trust boundary. Only the worker profile uses full session fences; an independently operated service or stateless backend authorizes with `authority_id` and `authority_epoch`. Reject unmet limits, incompatible contracts, embedded execution when external isolation is required, missing grants, unsupported resource requirements and stale fences before effects. An executor with only invoke/3 cannot service a live reference. Resource support adds open_scope/3, close_scope/3 and release/4 together. Eligibility snapshots and notifications form a separate protocol. Streams, scheduling, custody and durable jobs each carry their own obligations. A callback existing on a module cannot prove a particular target supports it.

Only the worker profile uses session fences. An embedded deployment requires separate review of artifact identity and scheduler safety. A command accepts no live references and must preserve uncertainty once spawn might have succeeded. Identity for an operation, a deployment, a resource and an attempt must remain distinct. The distributed envelope carries portable request and placement facts only. A local adapter, PID or credential cannot cross this boundary.

## Preserve the minimal execution path

The [ecosystem-scale objective](../vision.md) depends on keeping the simplest operation simple. A borrowed invoke-only backend pays for neutral validation, actual admission and correlated settlement, not for unselected worker lifecycle, registry, framing, resource or custody machinery. The common operation contract does not require identical latency, cancellation, fault containment or transfer cost across backends. Compare supported profiles against a native baseline before advertising performance. Never use an embedded optimization to bypass an external-isolation requirement.

The host can compose different execution profiles in one application without a common lifecycle controller. Streams, durable jobs and live-resource interactions retain distinct contracts. Large buffers and batching remain explicit, qualified extensions; do not turn a unary copy protocol into a universal bulk data plane.

## Compose by guarantees

| Case | Entry | Guarantees and limits |
|---|---|---|
| One-shot command | Sub.spawn, bounded drain and wait | Explicit argv and exit parser. Dispatch may begin at spawn. No synthetic handshake. |
| Signal or termination | Custody operation on a live session | OS acceptance cannot settle a semantic call. |
| Framed stdio or OTP Port | Binding if peer supports the session protocol | Framing alone proves neither readiness nor descendant control. Bound output, reserve diagnostics separately. |
| Local Rust guest | Authenticated loopback binding | First new transport. Sub owns the process, only bootstrap and diagnostics use console. |
| Python gRPC or independently operated service | Existing Binding, attached or managed | Preserve lease, peer authentication and scope guarantees. No local launch for a remote service. |
| WebSocket or HTTP | Optional adapter | Require explicit peer, request correlation, flow control and loss rules. Webpack is build tooling. |
| Rustler NIF | Explicit local executor | No Sub, fake peer or transport. Admit only reviewed bounded functions with an explicit scheduler, memory and crash policy. |
| Native media pipeline | Guest-local processing | Keep raw frames and PCM local. Shared buffers require a separately negotiated lifetime, locality, byte cap and release protocol. |

One operation can be lowered to multiple backends only if each meets its required semantics. Select a route before attempting work. No downgrade from process isolation to a NIF, no reconnect-and-replay, no hidden network fallback. A socket type says nothing about method support. Preserve Core.Request, Outcome, Trace and Requirements across invocation paths. An observed guest failure is completed with an error. Reject before dispatch. Report unknown after possible dispatch without a matching settlement.

## Direct session lifecycle

Sub Direct is VM-bound. Windows owns a Job, Linux owns the root only. The existing Lifecycle.Provider requires persistent intent, inventory, reconciliation and proof of absence after failure. Keep those obligations intact. A direct owner uses a separate volatile session. No durable receipt, no survival promise and no Linux tree guarantee.

1. Host starts a supervised owner with a pinned executable, explicit limits, owner monitor and finite startup deadline. Retain the Sub handle before waiting for readiness. Start monitor and bounded stderr drain immediately. Track acquisition uncertainty even if startup times out.
2. Bind local-only, provision a per-launch secret over private inherited bootstrap I/O, never argv or logs. Authenticate both directions using a vetted secure channel with launch-specific trust. Bind the handshake to the expected worker, fresh incarnation, protocol, deployment identity and limits. A port number and a self-reported digest confer no authority.
3. Use Endpoint attached to that authenticated session. The host owns Sub separately. Pass only the live session reference to Binding.connect. Reject stale or second attachments. Couple owner, transport and endpoint deaths, invalidate credentials on loss. Do not call the recoverable owned-worker path. Pin PID and approved fence for direct calls. Install the verified catalog and enforce principal-bound grants through `admission_policy` at dispatch.
4. Revoke admission immediately on owner loss, lock or pause. Fence late events before draining. Bound disconnect and cancellation, then terminate via Sub and observe actual status and drain. A cancel acknowledgement, TCP close or missing monitor does not prove cessation. Quarantine uncertain capacity until resolved. Never silently replace a lost owner with a new generation.
5. No persistent recovery claim on VM death. Require an independently enforced peer lease or EOF shutdown for loss of the authorizing owner while the VM lives. Qualify host crash, stuck native calls, partial bootstrap, output saturation and cleanup on each OS.

## Event delivery

A sampling call is unary. A watch is a separately negotiated F01 producer with a fenced stream ID, bounded item and byte credit, ordered sequence, explicit gaps, cancellation and terminal status. A producer may coalesce dirty hints only under a declared loss policy. A gap invalidates Glim's baseline. Never send a frame per mailbox message without demand. Endpoint.subscribe reports eligibility only. Keep the serial request slot free after opening a feed. Reserve independent control capacity for revoke and shutdown. Separate data and control connections if a large response can starve control. A second socket does not make a serial guest concurrent. Until qualified use explicit sampling and existing watcher hints.

The transport owns framing, byte limits before decoding, correlation and authenticated session loss. The generated dispatcher sees an operation and typed values only. A guest must reject an unknown interface or export before calling user code. No wire format, gRPC mandate, executable count or latency target is frozen here.

## Independent profiles

Resource domains, operation-bound trust modes, requirement conjunction and future capacity/stream/durable intent boundaries are defined in [foundations](foundations.md). `Scope` and `Handle` resource fences use `domain_id`/`domain_epoch`; worker transports retain their actual worker/session fences. Core.Value is copied control-plane data; optional native-local and bulk-transfer representations are not part of mandatory invocation.
