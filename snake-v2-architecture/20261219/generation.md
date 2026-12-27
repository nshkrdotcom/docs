# Binding generation without a universal language ABI

> **Status:** original December 19 design amendment with current-source corrections. See the [current source baseline](../current-state.md) for the latest inspected implementation and qualification boundaries; retain the design targets beyond that subset.


**[D-43–49 · Foundation freeze](../foundation-freeze.md)** · Schema-first declarations and discovery share one reviewed OperationIR. Rich declarations require qualified emitters before they can generate callable exports.


**[D-40–42 · Execution authority, late lowering and principals](../execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](../contract-ownership.md)

[Amendment](README.md)

The reusable unit is an approved operation contract, identified by semantic `operation_id` and callable `interface_id` independently of Elixir wrapper spelling, sibling exports and `generation_id`. Each native `binding_id` pins the language ABI and lowering. Keep one offline build interface with language-specific observations, selection and emission. Share invocation and settlement. Preserve native language semantics and language-natural generated wrappers instead of forcing Python object handles into Rust or Rust ownership into Python.

## Evidence to an executable operation

1. The build owner resolves dependencies. Record package identity, target, interpreter or toolchain, lock inputs, features and source digests. No installs, imports, filesystem traversal or subprocess launches inside the compiler.
2. An observer records a bounded inventory and the scope it actually examined. Preserve public lookup paths, origins, aliases, signature alternatives, default presence, evidence source, uncertainty and failures. A discovered name grants no execution rights.
3. The pure Surface planner selects candidates and produces a reviewable ledger. The authoritative reviewed `Surface.plan` retains the validated lowering records; `Surface.emit(plan, expected_id)` emits those records without re-observing or reselecting. The input to each emitter is a selected operation with a namespace, public name, foreign route, kind, receiver, parameter passing and presence, result, error and resource semantics, execution shape, limits, cancellation, provenance and lowering references. Keep language-specific facts alongside this common contract. Reject ambiguous lowering.
4. The build emits documented Elixir calls, typespecs, host authority definitions, guest exports and artifact hashes into a fresh tree. Inspect the generated public API, compile against actual dependencies and approve the resulting release separately. The runtime imports none of the compiler or acquisition tooling.
5. Each call supplies its own context. Runtime builds a bounded semantic invocation and requirements. The selected authority constructs the concrete operation. Request, attempt, trace, deadline, owner, PID, port, pool and deployment identity stay outside the compiler contract. Preserve completed values, completed semantic errors, pre-dispatch rejection and uncertain execution. Never substitute a backend or replay on ambiguity.

### Review a selection

    mix snakebridge.bind libraries.json --plan
    mix snakebridge.bind libraries.json generated --expect-plan REVIEW_ID

The one-command bind is useful for initial generation. For repeat builds pin the plan returned by review. Use the same mode for both commands. A changed pin blocks output. A review ID detects drift and grants no release authority.

| Decision | Rule |
|---|---|
| Hard restrictions | Exclude unsafe, unrepresentable or unavailable operations. Explicitly requesting one blocks emission. |
| Consumer rules | Use exact Python identity arrays or Rust paths. Reject unknown, duplicate or contradictory routes. An empty preferred list remains empty. |
| Preferred default | Follow declared public intent, version-scoped recipes and supported root routes. A recipe can narrow a large declared API. Hidden, deprecated and merely inferred routes need separate review. |
| Full | Account for every candidate within the recorded scope, including failures, exclusions, aliases and unsupported cases. Emit only representable operations. |
| Review limits | Initial budgets are 64 preferred and 1,024 full exports per library. Block on overflow, empty selection, conflicting names or normalized output collisions. Narrow or partition deliberately. |
| Changes | Compare public names and arities, argument passing, defaults, types, ownership, result, errors and lowering. Require review on API growth even when compilation succeeds. |

The initial design supports explicit routes and a bounded root heuristic. Recipe and package-manifest design shapes and pair-level diffs exist; recipe execution, proven alias unification, general re-export resolution, richer semantic diff classification and automated publication remain open. Never merge routes by spelling alone. An overload needs unambiguous dispatch. Reserve framework and host namespaces.

### Keep identities separate

| Identity | What changes it |
|---|---|
| Resolved inputs and evidence | Toolchain, target, source, features, package environment, observation scope or evidence |
| Operation identity (`operation_id`) | Language-scoped origin, upstream item, kind and projection by default. Shared mappings require qualification. Unaffected by Elixir wrapper spelling, doc edits or sibling exports |
| Callable contract (`interface_id`) | Operation identity and canonical parameter/result/resource/effect semantics. Unaffected by unrelated exports |
| Native binding (`binding_id`) | Pair plus native identity, language, ABI, semantic shape and lowering |
| Public API (`public_api_id`) | Reviewed routes, module and function names, arity, argument, return and error conventions |
| Documentation | Prose and rendered signatures. A prose edit alone preserves every `operation_id` and `interface_id` |
| Review plan and generation (`generation_id`) | Selected surface, wrapper module/function names, exclusions, blockers and canonical plan inputs |
| Output and deployable artifact | Exact generated bytes, compiled artifacts and release provenance |
| Deployment and authority approval | Host `Admission` policy over trusted deployment evidence, isolation, current authority (service epoch or worker fence) and an explicit per-operation grant |

The compiler issues [versioned callable fingerprints](../boundaries.md#callable-fingerprints). Read the plan ID through `Surface.review/1`. The snapshot and lowering fields are private. See [Rust workspace ownership](../native-rust.md) for the paired SDK and adapter.

Use distinct namespaces and guests for incompatible dependency versions. Never infer binary approval from an identical interface or embed `generation_id` into per-call runtime requirements. The Python manifest stores canonical plan, aggregate interface and generation digests separately. The batch inventory records per-library evidence, documentation and operation contract hashes, the shared review ID and exact emitted file hashes. Distribution still needs authenticated build evidence.

## Dynamic frontend

Prefer recorded evidence and static source. The standard-library [AST](https://docs.python.org/3/library/ast.html) observer covers direct public functions in one module. It records positional-only and keyword-only forms without evaluating annotations or defaults. Treat decorators, dynamic modules, stubs, native extensions and missing signatures as separate evidence cases. Explicitly approved runtime inspection uses a selected interpreter and bounded subprocess. See [signature inspection](https://docs.python.org/3/library/inspect.html#inspect.signature). The linked observer runs on Linux and Windows using native containment. Neither path grants sandbox guarantees.

The default remains `Math.isqrt(ctx, [144], %{})` even with improved signature evidence. Only an explicitly reviewed positional row over a fixed required signature permits `Math.isqrt(ctx, 144)`. Pin the complete `public_api` list per library and selection. Reject unavailable projections or drift. Typed contract-bound receivers remain deferred; the existing trusted-dynamic resource APIs retain explicit scope semantics. Preserve omitted defaults separately from nil, reject duplicate keywords and never convert positional-only parameters to keywords. Later convenience options must enforce required keyword-only arguments and reject positional gaps. Unknown signatures require declared bounded dynamic values or a scoped resource profile. Arbitrary callbacks are deferred.

In the [linked consumer](../initial-build.md), the host approves an export table with the exact operation and interface IDs, binding ID, module, symbol, source digest and named inputs, parameter rules and output type. The Python handler loads the selected functions at startup and verifies source evidence before readiness. Callers cannot supply import paths. This profile requires trusted modules. Dynamic calls and generated receiver methods are separate capabilities.

[Add a Python package or Rust crate](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/onboarding.md) describes the single manifest path. Review with `mix snakebridge.bind inputs.json --plan`, then generate and prepare with `mix snakebridge.bind inputs.json out --expect-plan ID --prepare`. Preparation checks the generated files and refuses edited output. Python observation reconciles live signatures with adjacent or installed stubs. Incompatible overloads stay visible for review.

The [linked manifest](https://github.com/nshkrdotcom/snakebridge/blob/main/examples/libraries.json) authorizes runtime inspection per Python entry. The worker enumerates public module members, collects signatures and reads adjacent stubs without evaluating annotations. The linked compiler accepts synchronous module functions callable with one positional argument. It uses Pillow annotations directly. Ordered alternatives narrow orjson’s stub types to bytes and JSON. A compression policy identifies the compressor by call shape and the stream opener by its binary read default. Compression accepts positional bytes plus optional keyword fields. Decompression reads through an in-memory stream up to 256 KiB plus one overflow byte. The raw one-shot decoder stays blocked. A type hint cannot establish a resource bound.

The caller can supply an exact Python version. Startup verifies reviewed module bytes, including selected defining modules and observed native package extensions, after import. Built-in and frozen evidence identifies the executable. Trusted provisioning still owns transitive dependencies, interpreter libraries, bytecode and import-time effects.

Use `mix snakebridge.bind libraries.json --plan` in the prepared examples project to inspect selection and omissions. Pass the combined review ID to `--expect-plan` when emitting to a new directory. Both entry points default to preferred selection and honor exclusions. Explicit full mode conflicts with a linked preferred list. Reapply the complete public API to pin names and arity. The runner plans each language separately and retains its source inventory and review in `generated/<language>.review.json`. The plan identity and executable release pin have different purposes.

## Compiled frontend

Start with a locked crate, target, features and a positive selection of public paths. A source observer may infer simple signatures. Allow explicit typed declarations when source metadata is incomplete. Record the resolved Cargo inputs, observer version, target, cfg and features. Use the Rust compiler as the authority for actual visibility and types. No scanning arbitrary symbols at runtime. Avoid making nightly rustdoc JSON a mandatory build dependency. The [UniFFI metadata model](https://docs.rs/uniffi_meta/) illustrates the value of explicit exported interfaces.

The linked compiler emits an Elixir facade and a sorted Rust export table. Each entry calls the selected crate through its checked Rust signature. Reviewed owned types include `i64`, `String`, `Vec<u8>` and `Vec<i64>`. Direct owned bindings accept `Result<i64, String>` and `Result<Vec<u8>, String>` as outputs only. The [linked source frontend](../native-rust.md#current-external-example) also supports selected generic deserializers, reader constructors, BMP dimensions and format detection through reviewed conversions. Both map a native error to a completed foreign error. Scoped buffers use explicit retain and read projections. The consumer compiles its own executable against the Pit driver and the Bridge adapter.

For example a pinned dependency can export a function taking String and returning String directly. A Windows foreground query returning handles and borrowed title data needs a deliberate Rust facade producing an owned snapshot. Broader record, optional and tagged result mappings need separate proofs. Generate both codecs from one schema. A domain facade owns COM affinity, lifetimes, confinement and redaction. Generic functions require explicit concrete instantiations. Stateful resources require a separate scoped profile. Raw Win32 handles never become portable IDs.

Separate each operation's `operation_id` and `interface_id` from generation identity and from deployment approval (binary digest, Cargo.lock, features, target, compiler, isolation and build provenance). Adding a sibling export or renaming an Elixir wrapper leaves existing operation contracts valid; rebuilding the same interface still requires explicit deployment approval. Never derive permission from peer capability advertisements or hash deployment addresses, transport or pool policy into generated wrappers. Compare operation contracts before accepting generation changes.

## Later frontends

C++ starts with an allowlisted C ABI or reviewed typed facade with explicit exception and allocator boundaries. Go and Zig can emit static dispatch from the same owned-value subset. TypeScript needs runtime validation and a pinned JS environment. Each frontend must explain ownership, errors, cancellation and concurrency. Share the owned subset where it fits. Add NIF emission as a separate build target reusing typed adapters and generated Elixir calls, never as an automatic optimization.

## Scaling integrations as a compiler discipline

The [ecosystem strategy](../vision.md#4-scale-the-integration-factory-not-the-number-of-bespoke-bridges) treats each reviewed operation as a reusable contract, not each generated file as a new library implementation. Reuse observer adapters, shape mappings, semantic lowering, emission templates, guest SDKs and conformance vectors. A contribution records resolved inputs, selection and explicit exclusions, native comparison fixtures, reviewed domain facades where necessary and supported profile evidence. No new transport or supervisor should be needed simply because a new crate is selected.

Classify a gap before extending the architecture: shared language evidence or type mapping belongs in the frontend; backend behavior belongs in an execution profile; domain ownership and policy belong in a reviewed facade or host. Unsupported cases remain visible. Keep generated source and upstream provenance together with coverage and exact artifact hashes. Do not require a central registry or runtime code generation to participate.

Record candidate, selected, emitted, compiled and qualified coverage separately for each pinned library and profile. Measure the authored changes and human effort needed for each additional library and upgrade, separating domain work from repeated mechanical glue. See [ecosystem qualification](../qualification.md#x--ecosystem-scale-and-integration-economics). The initial budgets and review rules above remain in force; broader inventories are partitioned deliberately.

## Current generation boundary

The initial Rust input is a trusted observation, supplied explicitly or produced by the bounded single-module syn observer. A recorded Cargo metadata graph can select one exact package ID, library source and feature set. The plan records declared target and toolchain plus module and lock digests. This is evidence about the selected inputs. It cannot prove transitive coverage. The [current build](../initial-build.md) compiles a typed Rust guest with Cargo and runs it locally or through a native agent. Richer owned types, automated distribution and direct network hosting by a guest require additional work. Distribution signing and NIF emission have separate gates. Keep the compiler pure. Build scripts and proc macros run only in the explicit trusted build phase. No dependency installation, source inspection or compilation during invocation.

## Qualification sequence and stopping rules

1. Generate a small Python math surface from verified observations and an owned Rust function. Establish one concrete specialization of [hex](https://docs.rs/hex/) through a reviewed facade. Keep unsupported byte codecs explicit until implemented. Compare named calls, errors and docs in both Direct and Full.
2. Qualify native Linux and Windows x86_64-pc-windows-msvc, including failure after dispatch, resource fencing, teardown and release-only execution. A stable [Cargo metadata](https://doc.rust-lang.org/cargo/commands/cargo-metadata.html) resolution and typed compile check must precede claims about dependency coverage. Keep any pinned [rustdoc JSON](https://doc.rust-lang.org/rustdoc/unstable-features.html) adapter optional.
3. Exercise DSPy and image processing through small native facades. Record manual domain code separately from transport, build and wrapper glue. If each dependency needs a supervisor or protocol, fix the shared execution layer. If manual type declarations dominate, improve discovery before adding languages. If dispatch loses ownership or error semantics, narrow the admitted surface.
4. Build local [ExDoc](https://hexdocs.pm/ex_doc/readme.html) for all emitted operations, including contracts, examples, unsupported coverage, attribution and original API links where permitted. Partition large publication sets. Keep complete local documentation. Approve embedded Rust only after external guest and resource contracts qualify.

Production policy still needs explicit observer trust, workload-specific memory and response limits and representative consumer measurements. Initial assumptions are approved build inputs and bounded copied values. These stages describe the release gates, with no qualification implied.

## Canonical IR, frontend and package seams

The precise contract and current limitations are in [foundations](foundations.md#1-compiler-a-reviewed-plan-is-the-authority). Build adapters produce reviewed projections; the Runtime adapter is selected by explicit local ABI map. `Integration.Recipe` and `PackageManifest` are design shapes. Published integrations must establish origin and namespace rights, qualified artifact closure and canonical runtime dependencies. Do not treat a local fallback origin or a generated manifest as authorization.
