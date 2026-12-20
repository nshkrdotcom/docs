# 19 December 2026 · Direct execution and generated foreign bindings

**Start with [operation execution](execution.md), [binding generation](generation.md) and [Lite and Full source compositions](lite.md).** This is the current dependency and runtime decision.
The [minimum direct release contract](acceptance.md) defines the first mandatory concurrent consumer suite.
Start with [direct deployments, generated docs and identity](composition.md) for the current defaults and coverage boundaries.
See [evolving Sub](custody.md) for optional Mix composition, deployment policy and future reclaim versus adoption.
Architecture amendment for RFC 002. Supersedes the Python-only scope of Bridge and the assumption that the welded default is the minimum deployment. Use the current Python ABI, guest, gRPC binding, managed worker and durable recovery requirements for their respective profiles. Only current-format data is in scope. This is design and skeleton work. No transport has gained qualification.

## Why this amendment matters

The [ecosystem vision](../vision.md) is to decouple application architecture from the library ecosystem. Operation-centric execution makes the simple path independent of worker machinery; the binding compiler turns approved foreign interfaces into reusable Elixir integrations. Rust-first expansion and Python parity are the initial forcing functions. Build shared type mappings, emission, documentation and qualification once and reuse them across library families. The goal is a shrinking marginal cost of integration, not a large count of unqualified wrappers.

See the [architecture review](architecture-review.md) for the end-to-end critique of the compiler, runtime, deployment and release contracts.

## What a consumer buys

Menu Nook chooses what to collect, grants access, handles revocation and translates results into authorized evidence. Jarvis never imports a collector. Glim is a Windows observation library in Menu Nook. It understands the difference between file replacement and byte equality. Neither Snake project should understand that distinction.

A consumer with a CLI and a stable exit convention can use Sub alone. A Rust library consumer selects exports once, builds a guest and imports generated functions taking an explicit context. A Python consumer keeps the vLLM/DSPex workflow of declaring a library and compiling wrappers. Both can invoke through a suitable backend without starting a registry, pool, scheduler, database, environment manager or runtime compiler. A copied operation needs no endpoint unless its selected backend uses one.

| Decision | Owner | Binding commitment |
|---|---|---|
| Which functions exist and what do arguments mean? | Bridge language frontend | Explicit export list, language ABI and per-operation semantic and callable contract IDs |
| Which execution can serve this request? | Pit Core and selected executor | Advisory suitability plus dispatch admission over trusted deployment evidence, isolation, host grant, attempt identity and uncertainty |
| Who owns a process? | Host with Sub Direct or recoverable lifecycle provider | Separate session lifetime from durable recovery |
| How does a request travel? | Selected binding or local executor | No transport names in generated functions |
| What does a reading establish? | Glim | Typed observations, intervals, coverage and loss |
| Which readings are permitted and retained? | Menu Nook via Jarvis authority | A watcher receipt confers no read rights |

## The minimum deployed graph

    host -> SnakeBridge.Lite -> Snakepit.Lite
    generated Elixir -> Bridge Runtime -> Pit Core
    context -> invoke-only backend
    optional persistent profile -> Pit Worker.Direct -> Endpoint -> chosen Binding -> guest
    optional managed profile -> Direct session owner -> Sub
    build only: observer -> Bridge Compiler -> Elixir + guest dispatch

Use Runtime, Core and an explicit executor for the smallest generated call. The Lite roots supply acquisition helpers. Add Worker for persistent connections. Only a worker context pins an endpoint. No per-call lookup or duplicate admission process. A shared process can implement both session ownership and binding I/O if it never blocks revocation on data. Keep pools, Jobs, systemd operations, grpc, Python tooling and SQLite out of the required graph. Systemd custody belongs to the optional Managed profile. No systemd service is needed for the minimum graph. Lite and Full must coexist in one dependency graph with a single canonical owner per shared OTP app, module and private asset. Current flat Weld roots remain isolated Full fixtures blocked from release publication. Never load duplicate Core or Runtime modules from two artifacts.

## Build sequence

1. Use the Rust frontend to generate both sides of one real copied call. Keep the Python observer and compiler working through the same build entry. Lock the interface before selecting deployment. See [generation](generation.md).
2. Complete the Sub session owner and one authenticated local socket binding with the Rust guest. Use the existing Endpoint for unary calls, including per-operation contract and deployment admission checks. No generic plugin registry. See [execution](execution.md).
3. Glim supplies typed Windows operations. Start with foreground and separately authorized file sampling after a Watchexec hint. Keep the old hint receipt independent. Invalidate on pause, session lock or owner loss. Require real Windows teardown and late-reply rejection before enabling collection. Add bounded event delivery when continuous observations require it.
4. Add a document operation outside Glim using the same generator and runtime. Use Python gRPC for a Python-specific analysis. The comparison is how much integration code remains in each consumer, especially codecs, process management and failure handling.
5. Add other backends only against real requirements. Preserve a separate profile for in-process native execution. Do not gate these steps on pools, durable jobs, independent Sub or new packaging.

After these slices, expand through the [representative library cohorts and staged roadmap](../vision.md#7-roadmap-earn-breadth-by-increasing-reuse). Measure shared versus library-specific work at each step; a new frontend is justified by evidence of reuse rather than language count. These expansion goals do not add prerequisites to the minimum release contract.

The first architecture failure would be requiring every new crate to implement a protocol or supervisor. The second would be needing a Python installation or grpc dependency to compile a Rust-only client. The third would be silently weakening cancellation, ownership or dispatch certainty when changing transport.

## Source landmarks

- [Snakepit direct executor and custody skeleton](https://github.com/nshkrdotcom/snakepit/blob/rfc/002-v2-architecture/guides/direct.md). Core and Worker remain usable without Sub. The optional extension contains acquisition, observation and cleanup effects.
- [SnakeBridge paired generation skeleton](https://github.com/nshkrdotcom/snakebridge/blob/rfc/002-v2-architecture/guides/multilingual.md). An offline Rust observer and typed manifest feed two emitters. Generated calls reuse context, approval, request validation and settlement.
- These are architecture sketches without build or runtime qualification. Next implement the supervised owner and authenticated local binding with the Rust guest codec, then add owned records for actual Windows snapshots. The current scalar profile cannot express a full desktop observation.

[Foundational refinement](foundations.md) is the current D-17–D-26 contract; earlier sections apply within the relevant execution profile.
