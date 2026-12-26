# 19 December 2026 · Direct execution and generated foreign bindings

> **Status:** original December 19 design amendment with current-source corrections. See the [current source baseline](../current-state.md) for the latest inspected implementation and qualification boundaries; retain the design targets beyond that subset.


For the working development path, start with [generated calls](../initial-build.md) and [custody](custody.md). Check target-specific behavior before relying on a design profile.

**[D-43–49 · Foundation freeze](../foundation-freeze.md)** · Use the current decisions for session, schema, packaging, authorization and recovery boundaries.


**[D-40–42 · Execution authority, late lowering and principals](../execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](../contract-ownership.md)

**[First Direct build](../initial-build.md)** · Rust and Python over local framed standard streams on Linux and Windows. See [release gates](acceptance.md).

**[Full system](../full-system.md)** · Source map and expansion through pooling, additional languages, durable work and distributed computing.

[Decisions D-27 through D-34](../boundaries.md) and [native Rust architecture](../native-rust.md) govern the execution, compiler and native boundaries of both compositions.

See [operation execution](execution.md), [binding generation](generation.md), [Direct and Full compositions](direct.md), [deployment defaults](composition.md) and [evolving Sub](custody.md) for the detailed contracts.

The initial source build covers both Python and Rust. Applications can start with a pinned Direct client and opt into managed composition when needed. Use the [current consumer and deployment instructions](../initial-build.md) to distinguish exercised behavior from design targets.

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

[Direct](direct.md) binds the generated client to one endpoint and one guest through the process provider. A borrowed executor requires only Runtime and Core. The [source graph](../diagrams/02_source_graph.md) separates the build tools and runtime.

## Build sequence

The [current first build](../initial-build.md#run-the-generated-examples) exercises five reviewed operations per language across Markdown, JSON, gzip and BMP thumbnails. Check the [host evidence](../current-state.md#qualified-development-evidence) before extending those claims to another deployment.

After these slices, expand through the [representative library cohorts and staged roadmap](../vision.md#7-roadmap-earn-breadth-by-increasing-reuse). Measure shared versus library-specific work at each step; a new frontend is justified by evidence of reuse rather than language count. These expansion goals do not add prerequisites to the minimum release contract.

The first architecture failure would be requiring every new crate to implement a protocol or supervisor. The second would be needing a Python installation or grpc dependency to compile a Rust-only client. The third would be silently weakening cancellation, ownership or dispatch certainty when changing transport.

## Source landmarks

- [Snakepit Direct executor and custody](https://github.com/nshkrdotcom/snakepit/blob/main/guides/direct.md). Core and Worker remain usable with a custom provider. The process adapter contains acquisition, observation and cleanup effects.
- [SnakeBridge paired generation](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/multilingual.md). An offline Rust observer and typed manifest feed two emitters. Generated calls reuse context, approval, request validation and settlement.
- The linked source consumer exercises approved unary exports. Desktop records, independent custody and release artifacts require separate qualification.
