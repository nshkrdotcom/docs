# Native Rust architecture

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


[Decisions D-27 through D-34](boundaries.md) · [First build](initial-build.md) · [Bridge workspace](https://github.com/nshkrdotcom/snakebridge/tree/main/native) · [Pit execution boundaries](https://github.com/nshkrdotcom/snakepit/blob/main/guides/execution_boundaries.md)

**Current preparation.** Select normal library dependencies for the host from locked Cargo metadata. Check reported source and features against the compiled library units and use the requested binary artifact from Cargo. Development dependencies can change metadata without changing the guest. A mismatch blocks preparation. These checks do not resolve every conditional export or prove arbitrary Rust semantics.

**Build one native library adapter that several hosts can use.** Generated Rust dispatch runs in external guests under linked and Independent custody on Linux and Windows. The future NIF, CLI, bulk transfer and affine-resource profiles stay disabled.

## Current external example

Bridge `examples/rust` owns the Markdown function and the Cargo graph. The linked observer uses locked metadata filtered to the rustc host to resolve direct dependencies and records public functions and inherent methods in configured public namespaces. The observer starts at each Cargo library target, follows ordinary module declarations and resolves direct named crate-local re-exports, including groups. The review records hashes for traversed files and imports without matching declarations. A missing projection can indicate a type with no callable methods. Macros, conditional visibility, aliases, custom module paths, glob imports and chained re-exports remain outside this traversal. Generated Rust calls specialize serde_json parsers and serializers to Value, drain flate2 readers with a 256 KiB output limit, convert an image format to its MIME type and use checked in-memory readers for BMP dimensions, pixel inspection and PNG crop output. Competing declarations for a route retain their owner and cfg evidence and block that route. The review lists unresolved imports separately with unknown kind. Rust compilation checks the public routes. Errors travel as completed foreign failures through the existing Pit contract.

The [generated clients](initial-build.md#run-the-generated-examples) exercise these calls with real dependencies. The general Rust emitter has a narrower scalar subset. Acceptance of a linked signature does not enable arbitrary nested collections, borrowed results, generic errors or a NIF.

## Build and deployment

```mermaid
flowchart TB
    CLI["Build CLI · reads sources"] --> OBS["Observer library · syntax inventory"]
    OBS --> PLAN["Bridge compiler · reviewed snapshot"]
    PLAN --> SDK["Generated Elixir functions and docs"]
    PLAN --> GEN["Generated Rust adapter"]
    S["Authenticated socket host"] --> G["Guest SDK · match and validate"]
    P["Framed stdio host"] --> G
    G --> GEN
    GEN --> D["Ordinary Rust library or concrete facade"]
    N["Future embedded adapter"] -. independent approval .-> D
```

| Owner | Boundary |
|---|---|
| Bridge `crates/observer` | The binary owns paths, limits and console I/O. The library takes source and selection as inputs. Keep syntax dependencies private. Syntax can report unresolved exports. Only a real target build establishes that dispatch compiles. |
| Bridge `crates/guest` | Safe library with no transport, async executor, Rustler, observer or BEAM dependency. The generated adapter and SDK are built as a compatible pair. |
| Consumer | Owns concrete dependency selection, feature combination, facades, generated modules, release manifest and host build. Use a separate module per generated table. Reject duplicate exact pairs in one dispatch domain. |
| Pit and the application | Pit owns execution and custody contracts. The host approves the deployment, supplies policy and provisions capacity. Neither selects Rust types or needs a Rust language plugin in Core. |

Keep the two private workspace crates until a real dependency or reuse boundary requires another. Centralize versions and lints in Cargo. Keep features additive across consumers. Select mutually exclusive deployment stacks in separate host compositions. Pin the consuming lockfile, target, features and compiler. Decide minimum compiler support, supported public traits and versioning before publication. An upstream Rust dependency type or memory layout cannot become an accidental foreign ABI.

## One dispatch

1. The host identifies the approved release and grants one exact request. Sub establishes custody. The binding authenticates the peer.
2. The session driver accepts bounded frames and gives its protocol engine input, elapsed time, demand and write completion. The engine requests effects. A gap or lost session revokes the channel. Never replay an operation after possible dispatch.
3. The guest checks the remaining budget, exact export pair and ABI. Only the SDK constructs the move-only `Matched` argument. The generated adapter consumes it, checks types and arity, then calls the concrete function.
4. Return a correlated result. An ordinary native error is a completed operation. A missing reply leaves execution uncertain. Keep the guest's classification separate from the host's evidence of delivery.

Use straightforward types for local invariants. Model session loss and revocation with explicit events because they cross process boundaries. Internal mutation is fine when the same starting state and inputs produce the same decisions. The private `protocol.rs` model is a design seam for framed hosts. No second generic RPC framework is required.

## Resource ownership and memory

Share immutable export tables, compiled artifacts and configuration. Each mutable domain owns a resource set, an epoch, a task budget and an execution lane. A thread-affine object must be created and released on that lane. The private `AffineDomain<T>` sketch keeps the owner local. Other lanes exchange bounded commands and scoped IDs. Do not promise `Send` or `Sync` for a value whose native contract forbids it.

| Representation | Lifetime and movement |
|---|---|
| Owned copy | Bounded strings, bytes, lists and records may cross the guest boundary. Validate total size and nesting before use. |
| Borrowed input | Keep the borrow within its owner's valid call lifetime. Do not retain it across suspension or return it as an address. |
| Local buffer or device allocation | Operate where the data lives. A token names one resource in one domain epoch. Refuse encoding as a copied value. |
| Future transfer | Agree on semantic type, representation, layout, size, locality, synchronization, access rights and cleanup on owner loss. Reject an unsupported route before copying. |

A model or image pipeline may use a native thread pool internally. Budget its threads alongside other guests and BEAM schedulers. One serial worker can still consume multiple cores. Every task must have a cancellation owner and an observer for terminal errors. Forbid reentrant entry by default. Release ordinary locks before awaiting or calling foreign code.

On revocation, stop new work, invalidate access, then drain or isolate active work. Close dependents before their parents on the owning lane. Keep capacity reserved until confirmed release or physical reclamation. Report unresolved cleanup explicitly. Destructors are a last local safeguard. They cannot promise completion of an external release.

## Before enabling a new native profile

- **C or C++** · Put any required unsafe code in a separate reviewed boundary crate. Document ABI, layout, allocator pairs, pointer and callback lifetimes, thread rules and unwind containment. Translate recoverable exceptions to typed errors inside the appropriate boundary. Require a failure case for each transfer of ownership.
- **Rustler NIF** · Require explicit VM fault-domain approval, a scheduler class and a bounded duration or offload policy. A resource exposed concurrently may only reference state safe for that access pattern. Use an owning lane for affine objects. A dirty scheduler does not isolate crashes. Reject a NIF when external isolation is required.
- **Bulk or streaming** · Require bounds, demand, gap reporting, synchronization and a witness for release during cancellation or owner death. Preserve batch operations where per-element conversion would dominate the work.
- **Additional host runtime** · Verify the same documented semantic operations against independent expected results. Demonstrate that disabling the new host removes its runtime dependencies. No blanket Tokio or Rayon requirement.

Qualify the [Direct release](20261219/acceptance.md) on framed standard streams alongside Python. Additional transports and embedded execution have separate gates.
