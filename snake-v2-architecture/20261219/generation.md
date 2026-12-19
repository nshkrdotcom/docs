# Binding generation without a universal language ABI

[Amendment](README.md)

The reusable unit is an approved export, identified by language ABI, interface ID and operation. Keep one offline build interface with language-specific observations, selection and emission. Share invocation and settlement. Preserve native language semantics instead of forcing Python object handles into Rust or Rust ownership into Python.

## Dynamic frontend

Keep the v2 observation assets, pure plan, export checks, generated modules, runtime ABI 2 and Python guest. vLLM and DSPex demonstrate the desired consumer workflow on v1, not compatibility evidence for v2. Preserve keywords, omitted defaults, descriptors, scope ownership and cursors. Dynamic calls continue through Python.lower. Environment approval and registration remain host decisions. Python can use the existing gRPC binding with a single direct worker.

## Compiled frontend

Start with a locked crate, target, features and a positive selection of public paths. A source observer may infer simple signatures. Allow explicit typed declarations when source metadata is incomplete. Record the resolved Cargo inputs, observer version, target, cfg and features. Use the Rust compiler as the authority for actual visibility and types. No scanning arbitrary symbols at runtime. Avoid making nightly rustdoc JSON a mandatory build dependency. The [UniFFI metadata model](https://docs.rs/uniffi_meta/) illustrates the value of explicit exported interfaces.

One plan emits an Elixir facade and static Rust match arms. The first skeleton accepts explicit signatures for owned strings, booleans and signed 64-bit integers, including zero arguments. A function such as a selected string transformation requires no handwritten RPC handler. Generated dispatch takes typed arguments, checks arity and returns a typed result. No dynamic symbol lookup. The guest SDK maps those types to Core.Value and checks the namespace and interface. Unsupported types fail generation. Do not serialize pointers.

For example a pinned dependency can export a function taking String and returning String directly. A Windows foreground query returning handles and borrowed title data needs a deliberate Rust facade producing an owned snapshot. Next add records, bytes, lists, option and tagged result types. Generate both codecs from one schema. A domain facade owns COM affinity, lifetimes, confinement and redaction. Generic functions require explicit concrete instantiations. Stateful resources require a separate scoped profile. Raw Win32 handles never become portable IDs.

Separate the interface fingerprint (ABI, exported names, types and mapping) from deployment approval (binary digest, Cargo.lock, features, target, compiler and build provenance). Rebuilding the same interface does not authorize new code. Bind requirements to the authenticated peer. Never hash deployment addresses, transport or pool policy into generated wrappers. Compare exports before accepting generation changes.

## Later frontends

C++ starts with an allowlisted C ABI or reviewed typed facade with explicit exception and allocator boundaries. Go and Zig can emit static dispatch from the same owned-value subset. TypeScript needs runtime validation and a pinned JS environment. Each frontend must explain ownership, errors, cancellation and concurrency. Share the owned subset where it fits. Add NIF emission as a separate build target reusing typed adapters and generated Elixir calls, never as an automatic optimization.

## Skeleton boundary

The initial Rust input is a trusted observation, supplied explicitly or produced by the bounded single-module syn observer. Automatic Cargo observation, structured types, guest network hosting, build staging, signing and NIF emission are follow-on work. Keep the compiler pure. Build scripts and proc macros run only in the explicit trusted build phase. No dependency installation, source inspection or compilation during invocation.
