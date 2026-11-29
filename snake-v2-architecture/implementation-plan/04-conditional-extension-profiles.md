# Optional execution profiles and deliberate scope limits

**Post-remediation entry conditions.** The current initial profile is still serial, unary gRPC with pull cursors, one BEAM authority and conservative uncertainty handling. Neither new body/ABI nor versioned custody/Plan encoding automatically enables an optional profile. Positive clean handoff and narrow retry-safe cleanup are initial obligations; recovery of arbitrary uncertain effects, durable acceptance and automated migration remain conditional. See [implementation status](../implementation-status.md) and the [remediation plan](../remediation-plan/README.md).

The initial profile is process-contained serial Python execution over authenticated gRPC with unary operations, explicitly owned resource scopes and pull cursors. Local and networked guests are both included. A future profile must provide its own capabilities and actual authority/containment guarantees; a feature flag or prototype is not enough.

## F01 — Push and bidirectional streaming

**Conditional | Confidence: 94% to retain the extension requirement; 60% to implement in the first profile**

Progress, token output and producer-driven streaming require more than unary pull. Preserve pull cursors as the default. A future push/bidirectional profile needs explicit stream identity, bounded demand/credit, ordering, backpressure, terminal outcomes, cancellation, producer lifetime and cessation evidence. Do not add an unbounded relay or separate scheduler/serializer. Bounded batch pull may suffice.

## F02 — Host callbacks and bidirectional tools

**Conditional | Confidence: 95% to defer until the authority model is specified; 58% to implement immediately**

Python-to-Elixir callbacks are revocable capabilities, not arbitrary function names. Define host registration authority, argument/return values, owner/scope lifetime, causal IDs, direction-specific admission, bounded nesting and cancellation. Decide whether retained Python callables may outlive a request. Reject synchronous reentry that deadlocks a serial endpoint or design a distinct profile. Named guest operations do not require callbacks.

## F03 — Concurrent, threaded and free-threaded guests

**Conditional | Confidence: 96% to keep distinct from serial admission; 55% to implement now**

A concurrent or free-threaded guest must advertise actual bounded admission, scope/resource concurrency, adapter and native-library safety, task/thread ownership, cancellation and quiescence. GIL/free-threaded compatibility is an environment fact. Separate process workers remain useful for isolation. A pool reservation or thread count is not a concurrency guarantee; ordinary awaitables do not require parallel admissions.

## F04 — Embedded runtimes and alternate transports

**Conditional | Confidence: 95% to preserve the existing extension boundary; 45% to implement an embedded profile now**

Alternate bindings and embedded Python/NIF execution use the same neutral ports only when their actual guarantees match. An alternate transport may be implemented independently of another language; neither must require a new pool or a different generated-binding API. In-process native faults have a different crash domain; cancellation, reentrancy, heap ownership, scheduling and reclamation must be explicit. An embedded pointer is not a portable handle. Do not put Python or Rust/NIF dependencies into neutral Core.

## F05 — Large tensors, binary data plane and zero-copy

**Conditional | Confidence: 95% to reserve explicit data-plane semantics; 62% to implement bulk-copy improvements early; 42% for initial zero-copy**

Large binary and tensor results merit explicit bounded bulk-copy and later shared-buffer profiles. Preserve dtype/shape/stride, device/locality, memory ownership, lifetime, synchronization and transfer limits. Remote zero-copy is not implied by local shared memory or a resource token. Reuse numerical/data ecosystems rather than implementing a universal tensor or GPU scheduler.

A future data-plane capability must specify element/shape/stride metadata as needed, byte bounds, placement/locality, exporter and consumer ownership, aliasing/mutability, synchronization/device events, release and crash recovery. A mapped pointer is not portable across machines. Copy fallback must be explicit. Prefer existing ecosystem formats and interfaces (Nx, Arrow, DLPack, where appropriate), not a homegrown tensor IR. The immediate copied-value contract should support efficient bytes and explicit remote materialization; measure representative payloads before choosing a bulk protocol. OS/process limits and handle-count limits remain distinct. No new Mix project until the chosen dependency or deployment boundary earns one.

Bulk transfer improvements can precede zero-copy; the initial copied-value contract remains the baseline.

## F06 — Durable jobs, multi-BEAM management and resumption

**Deferred | Confidence: 98% to keep separate from the synchronous FFI contract**

Durable jobs, multiple BEAM management authorities, resumption and automated failover have different acceptance and ownership contracts. Stored acceptance, progress/results, cancellation, replay, authenticated remote owner placement, membership and fencing must be designed independently. Trace IDs and retries cannot reconstruct arbitrary Python heaps. Reconnecting after an unknown result does not prove cessation; no same-incarnation resumption by default.

Distributed BEAM execution placement remains outside the initial local executor; same-incarnation recovery after uncertain execution is a designed alternative but requires separately established, negotiated positive recovery evidence; verified replacement is the default. Clean voluntary handoff can be supported without a general recovery mechanism.

## Profile selection summary

| Capability | Confidence in architectural provision | Confidence to implement initially | Disposition |
|---|---:|---:|---|
| Push/bidirectional streaming | 94% | 60% | Conditional; pull default |
| Host callbacks | 95% | 58% | Conditional; define revocation/reentrancy first |
| Concurrent/free-threaded Python | 96% | 55% | Conditional; serial admission remains default |
| Embedded runtime or alternate binding | 95% | 45% embedded | Conditional; distinct fault/containment profile |
| Bulk binary/tensor transfer | 95% | 62% | Conditional, bounded data-plane improvement |
| Zero-copy memory | 95% | 42% | Deferred pending locality, synchronization and lifetime model |
| Durable jobs / distributed BEAM / resumption | 98% to keep separate | — | Deferred to separate contracts |

## Distribution boundary

```text
Initial: one BEAM authority                     Future: multiple BEAM authorities
  local Registry                                  authority A <-- routing --> B
   |-- worker endpoint -> local guest               |                         |
   |-- worker endpoint -> network guest             v                         v
   `-- optional pools                             guests                    guests
```

The initial `Target.node` is Elixir-side authority placement and defaults to local; it is not a Python address. A future executor must supply authenticated remote owner placement, admission, leases/fencing, partition handling and remaining budget propagation. Do not introduce a global ledger, consensus service, replicated arbitrary Python heap or cluster framework prematurely. Durable work needs stored acceptance and result ownership; an invocation timeout or trace ID cannot implement that guarantee. No automatic uncertain replay, cross-worker live-resource migration, or unverified same-incarnation session resumption is promised. Stable pre-dispatch operation/resource identities and explicit publication settlement preserve a route to future durable acceptance and granular recovery; do not implement a general ledger before a qualified use case.

Domain-specific systems (model registries, GPU placement, Nx/tensor backends, numerical frameworks, inference schedulers, external environment managers, authentication/IAM, telemetry exporters and cluster coordination) remain independent integrations. The neutral execution boundary can carry their operations without duplicating their authorities.

## Compatible upgrades and qualified migrations

Ordinary release changes that preserve tested wire/ABI/record contracts do not require a destructive upgrade. Pinned compatibility combinations and case-specific migration of incompatible record formats may later be implemented by the existing provider/host deployment boundaries. Preserve original containment identity and unknown records. Compatibility modes must name tested contracts and require evidence; never add a no-op switch or general migration framework. See [Evolution contracts](../evolution-contracts.md).
