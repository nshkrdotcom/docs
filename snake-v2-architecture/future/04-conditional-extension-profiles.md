# Additional execution profiles

> **Design status:** future or separately qualified capabilities. The [current source baseline](../current-state.md) distinguishes actual implementation from these proposals. Do not treat examples or API shapes below as currently shipped interfaces.


[Architecture](../README.md) · [Future capabilities](README.md) · [Requirements](../requirements.md)

This chapter specifies future functionality. Existing execution and ownership contracts are constraints on these capabilities, not claims that the functionality is already available.


## F01 — Push and bidirectional streaming

Progress, token output and producer-driven streaming require more than unary pull. Preserve pull cursors as the default. A future push/bidirectional profile needs explicit stream identity, bounded demand/credit, ordering, backpressure, terminal outcomes, cancellation, producer lifetime and cessation evidence. Do not add an unbounded relay or separate scheduler/serializer. Bounded batch pull may suffice.

## F02 — Host callbacks and bidirectional tools

Python-to-Elixir callbacks are revocable capabilities, not arbitrary function names. Define host registration authority, argument/return values, owner/scope lifetime, causal IDs, direction-specific admission, bounded nesting and cancellation. Decide whether retained Python callables may outlive a request. Reject synchronous reentry that deadlocks a serial endpoint or design a distinct profile. Named guest operations do not require callbacks.

## F03 — Concurrent, threaded and free-threaded guests

A concurrent or free-threaded guest must advertise actual bounded admission, scope/resource concurrency, adapter and native-library safety, task/thread ownership, cancellation and quiescence. GIL/free-threaded compatibility is an environment fact. Separate process workers remain useful for isolation. A pool reservation or thread count is not a concurrency guarantee; ordinary awaitables do not require parallel admissions.

## F04 — Embedded runtimes and alternate transports

Alternate bindings and embedded Python/NIF execution use the same neutral ports only when their actual guarantees match. An alternate transport may be implemented independently of another language; neither must require a new pool or a different generated-binding API. In-process native faults have a different crash domain; cancellation, reentrancy, heap ownership, scheduling and reclamation must be explicit. An embedded pointer is not a portable handle. Do not put Python or Rust/NIF dependencies into neutral Core.

## F05 — Large tensors, binary data plane and zero-copy

Large binary and tensor results merit explicit bounded bulk-copy and later shared-buffer profiles. Preserve dtype/shape/stride, device/locality, memory ownership, lifetime, synchronization and transfer limits. Remote zero-copy is not implied by local shared memory or a resource token. Reuse numerical/data ecosystems rather than implementing a universal tensor or GPU scheduler.

A future data-plane capability must specify element/shape/stride metadata as needed, byte bounds, placement/locality, exporter and consumer ownership, aliasing/mutability, synchronization/device events, release and crash recovery. A mapped pointer is not portable across machines. Copy fallback must be explicit. Prefer existing ecosystem formats and interfaces (Nx, Arrow, DLPack, where appropriate), not a homegrown tensor IR. The immediate copied-value contract should support efficient bytes and explicit remote materialization; measure representative payloads before choosing a bulk protocol. OS/process limits and handle-count limits remain distinct. Data-plane ownership belongs to the supporting binding and semantic components.

Bulk transfer improvements can precede zero-copy; the initial copied-value contract remains the default.

## F06 — Distributed durable jobs, multi-BEAM management and resumption

[Single-host durable jobs](../local-jobs.md) are a required recovery capability with a proposed local storage implementation. Distributed jobs, multiple BEAM management authorities, resumption and automated failover have different acceptance and ownership contracts. Stored acceptance, progress/results, cancellation, replay, authenticated remote owner placement, membership and fencing must be designed independently. Trace IDs and retries cannot reconstruct arbitrary Python heaps. Reconnecting after an unknown result does not prove cessation; no same-incarnation resumption by default.

Distributed BEAM execution placement remains outside the initial local executor; same-incarnation recovery after uncertain execution is a designed alternative but requires separately established, negotiated positive recovery evidence; verified replacement is the default. Clean voluntary handoff can be supported without a general recovery mechanism.

## Distributed placement and durable execution

[Distributed execution](05-distributed-execution.md) specifies multi-BEAM placement and owner routing in detail, including the distinction between synchronous remote execution and durable jobs. Neither changes the neutral Core or requires a distributed guest heap. Domain systems such as GPU/model scheduling, numerical backends, external environment managers, identity management and cluster coordination remain independent integrations.

## Compatible upgrades and qualified migrations

Ordinary release changes that preserve tested wire/ABI/record contracts do not require a destructive upgrade. Pinned compatibility combinations and case-specific migration of incompatible record formats may later be implemented by the existing provider/host deployment boundaries. Preserve original containment identity and unknown records. Compatibility modes must name tested contracts and require evidence; never add a no-op switch or general migration framework. See [Evolution contracts](../evolution-contracts.md).

This future profile must preserve [the foundational refinement](../20261219/foundations.md): operation-bound admission, independent lifetime domains, representation and lifecycle-specific guarantees. A proposed capability is not qualification.
