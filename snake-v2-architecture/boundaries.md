# D-27 through D-34 · Decisions before building Direct

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)**

[First build](initial-build.md) · [Rust architecture](native-rust.md) · [Decision record](decisions.md) · [Consumer gates](20261219/acceptance.md)

These decisions extend [D-17 through D-26](20261219/foundations.md) across SnakeBridge and Snakepit. The same contracts apply to Direct and Full. The [current build](initial-build.md) exercises both languages with linked, local Independent and remote Independent custody. Additional profiles have separate acceptance gates.

## D-27 · A library owns the native operation

Keep ordinary Rust functions and types behind one reviewed adapter. The socket and stdio hosts call that adapter. A future CLI or NIF may reuse it after independent approval. This keeps the cost of adding a library separate from the cost of supporting a transport. A Rust-only consumer should be able to remove Python, gRPC and every Full component.

**Evidence** · B1 compiles the generated dispatch with the domain library and guest SDK alone. B2 runs the same operations across routes. Keep host processes, codecs and Cargo crate partitioning replaceable. See [native boundaries](native-rust.md).

## D-28 · Separate decisions from effects

| Pure decision | Caller supplies | Effect owner |
|---|---|---|
| Pit validates requests, checks capabilities and settles attempts | Exported function pairs, trusted facts, remaining budgets and correlated events | Host loads modules. Endpoint owns the decision to dispatch. |
| A framed protocol consumes an event and returns state and requested actions | Bounded bytes, time elapsed, write receipts, credit, gaps and revocation | One session driver owns sockets or pipes, timers, monitors and actual writes. |
| Bridge derives a reviewed snapshot and emitted artifacts | Recorded evidence and a trusted deterministic frontend | Observer owns resolution and acquisition. Build owns files and compiler processes. |

No core reads clocks, resolves modules from ambient VM state or selects a plugin from foreign text. The shell captures module exports. Injected compiler functions are trusted code with a determinism obligation. A third-party protocol stack may keep its own parser and event loop. Keep its effects behind Binding and translate its evidence into the same outcome contract. Avoid introducing a second settlement engine.

**Evidence** · P1 and P3 observe effects, correlation and uncertainty. B0 reorders input and replays the reviewed plan. The new protocol types describe the boundary only.

## D-29 · Mutable resources have one owner

The owner is a lifetime domain with an epoch. A worker can host a domain. A session carries access to it. An operation may borrow a resource while its scope remains valid. An independent service can retain its resources after a client disconnects. Sharing an immutable dispatch table never shares ownership of a mutable model, callback or buffer.

The host owns authorization and revocation. The domain owns use and destruction. The custody provider owns physical cleanup. Record each handoff separately. On replacement, reject stale domain epochs even if the same name and operation reappear. Affine resources are created, accessed and released on their owning lane.

**Evidence** · B3 covers foreign callers, closed scopes, released handles and cursors. B4 requires OS witnesses. Future native resources also need a wrong-lane case, dependency-ordered cleanup and owner loss during use.

## D-30 · Keep the stable surface small

| Consumer depends on | Remains internal |
|---|---|
| Documented generated functions, context acquisition and outcomes | Supervisor topology, endpoint state, local task identifiers and stop implementation |
| `Executor.invoke/3` and explicitly selected callback groups | Admission decisions, scheduler data and internal protocol events |
| `Surface.review/1` and the emission entry point | Snapshot fields, frontend syntax trees, query plans, caches and target lowering records |
| Versioned guest operation semantics and approved export tables | Rust data layout, generated dispatch functions, parser dependency types and native storage |

Preserve the direction of the Mix and Cargo graphs. Pit Core and the Bridge compiler have no external package dependencies. Worker and Direct consume Core. Runtime consumes Core contracts. Observers may depend on the compiler. Generated packages never require the compiler at runtime. Keep a single owner of each shared app, module and asset. Require a separate review before growing a mandatory callback group or publishing a new crate.

**Evidence** · P0 and B0 exercise the minimum executor and review surfaces. Verify resolved dependency graphs and simultaneous Direct/Full installation before publication. Local source composition alone cannot establish package coexistence.

## D-31 · Make consequential transitions explicit

```mermaid
flowchart LR
  Q["Received request"] --> V["Validate and select authority"]
  V --> A["Check grant, fence, scope and budget"]
  A --> D["Admitted · single local handoff"]
  D --> E["Possible dispatch"]
  E --> C["Correlated completion"]
  E --> U["Unknown · quarantine"]
  V --> X["Rejected"]
  A --> X
  E -->|proven nondispatch| X
```

Only the endpoint's final decision enters the managed worker dispatch path. Warmup is work. Owner-loss cleanup is restricted to the resource being closed. The binding may shorten the outgoing budget to account for elapsed time. Retain the exact authorized request locally. Changing authority, deployment, operation, arguments, scope or attempt requires fresh admission.

A Rust `Matched` value proves a unique local export pair, matching ABI and positive supplied budget. Generated code must still validate arity and arguments. Host permission and guest authentication remain independent checks. Local types prevent accidental misuse within a program. Every external boundary repeats validation.

**Evidence** · P0 rejects crossed pairs. P3 rejects stale correlation. B1 checks duplicate dispatch entries, wrong ABI and expired calls before entering user code. B3 checks the actual loaded guest.

## D-32 · Bound concurrency and account for cessation

Each task has one owner responsible for cancellation, observing the result and cleanup. Specify active calls, queued bytes, native threads and callback policy per execution lane. Direct admits one active call per worker, rejects contention and keeps unrelated workers independent. Account for native thread pools across instances. A blocked user call or full pipe must leave control and revocation responsive.

Use an absolute deadline only inside its local clock domain. Carry a decreasing duration across boundaries. A caller deadline settles the logical attempt. A physical slot stays charged until completion or positive cleanup evidence. An unresolved session is quarantined. Correlate trace, request, attempt and authority separately. Emit bounded reason codes without payloads or credentials.

**Evidence** · P2 parks one worker. P3 covers late replies, deadlines and gaps. B4 observes cleanup after normal stop, owner death and VM halt. Pool selection, executor runtime and scheduling algorithm remain open.

## D-33 · One semantic contract, several compiler representations

Recorded observation → language-specific inventory → validated operation semantics → opaque reviewed snapshot → target lowering → artifacts. All emitters consume the same reviewed generation. Keep unresolved evidence and explicit exclusions visible. Re-observation creates a new candidate subject to its own review.

| Change | Minimum review |
|---|---|
| Documentation only | Documentation and affected output files |
| Wrapper spelling or new sibling | Elixir surface and generated package. Preserve unchanged operation pairs. |
| Parameter, ownership, result or error semantics | Callable interface and affected dispatch entries |
| Native dependency, target, build flags or toolchain | Artifact closure and deployment approval even when interfaces match |

Keep per-operation dependency information available for future incremental work. A cache is optional. The [fingerprint contract](#callable-fingerprints) belongs to the compiler. Build pins, wire versions and approval remain independent.

### Callable fingerprints

The candidate encoder in `Compiler.Identity` hashes the UTF-8 bytes of `snakebridge.semantic/1`, one zero byte and one encoded tuple with SHA-256. Output is lowercase hex. Only the compiler issues these IDs. Guests consume opaque strings.

- The operation tuple contains `snakebridge.operation/3`, scope, item, projection and kind. Direct scope is `{:native, language, origin}`. Only a [qualified mapping](contract-ownership.md) can select `{:shared, family}` with the reviewed common item, projection, kind and semantics.
- The interface tuple contains `snakebridge.interface/4`, operation ID and boundary semantics. Exclude transport, compiled layout, doc text and sibling exports.
- The binding tuple contains `snakebridge.binding/1`, operation ID, interface ID, native language, ABI, origin, item, projection, kind, native semantics and lowering, in order.
- Encode each node with a one-byte ASCII tag and an unsigned big-endian 64-bit length. Scalars use byte lengths. Containers use element counts, or pair counts for maps.
- Tags `a`, `b`, `i` and `f` mean a closed atom name encoded in UTF-8, exact binary bytes, minimal decimal integer and big-endian binary64. Nil and booleans use their atom names. Preserve text bytes without implicit normalization. No foreign atom creation.
- Tags `l` and `t` preserve ordered list and tuple children. Tag `m` sorts pairs by encoded key bytes and concatenates each key followed by its value. Sort unordered signature alternatives by encoded bytes. Preserve parameter order. Reject unsupported shapes before emission.

The compiler's deterministic BEAM term hashes remain local review and build identifiers. Never infer a cross-language encoding from them. Before publishing callable IDs, freeze reference vectors covering both frontends, key permutations, signed values, Unicode and semantic changes on both targets. A different encoding requires a new version, review and regeneration. No compatibility reader is planned.

## D-34 · Keep native storage and FFI explicit

`Core.Value` carries bounded copied data. Scoped handles, native-local tokens and negotiated transfers have separate lifetimes. A semantic record may later use a native buffer, columnar batch or device allocation without changing its meaning. Reject incompatible representations before dispatch. An embedded executor requires explicit approval for its fault domain, scheduler, thread safety, memory, reentrancy and unwind behavior.

**Evidence** · P3 refuses local tokens nested inside copied arguments. B2 checks typed copied results. Native sharing, C interop and embedded execution each need their own [native release criteria](native-rust.md#before-enabling-a-new-native-profile).

## Review rule for future changes

For a change to an exported API, identity, ownership rule, mandatory dependency or failure guarantee, record the affected decision, consumer need, alternative, cost of reversal and smallest public scenario that would expose a violation. For local implementation choices, keep the change local. The [existing consumer gates](20261219/acceptance.md) remain the starting point.
