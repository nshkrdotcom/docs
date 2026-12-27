# 07 — Guest semantics, trust and resources

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

## Current source — selected linked semantic paths

```mermaid
flowchart TD
    E["Worker.Guest resolves the installed definition"] --> I{"Input and admission valid?"}
    I -->|No| Reject["Rejected before dispatch"]
    I -->|Yes| S["Named slots and aggregate copy budget"]
    S --> F{"PG2 invocation by language"}
    F --> PY["Python approved module function"]
    F --> RS["Rust typed dispatch"]
    PY -->|Return| V["Copied value or scoped buffer"]
    RS -->|Success| V
    PY -->|Exception| Error["Foreign error"]
    RS -->|Err| Error
    V -->|Fits the envelope| T["Correlated terminal response"]
    PY -->|Declared copied result limit| Error
    RS -->|Declared copied result limit| Error
    Error --> T
    T --> A["Authority assesses result and publication"]
    F -. Terminal evidence lost .-> U["Unknown after possible dispatch"]
```

Python uses the observed gzip compressor and a binary reader over bytes. Generated Rust code passes a byte slice to a flate2 reader constructor. Both read up to 256 KiB plus one overflow byte. This caps output, without promising a CPU or peak memory limit. Bridge admits complete uncompressed 24-bit BMPs with a 54-byte header, padded rows and dimensions up to 4096 within the copy budget. The dimension projections avoid pixel conversion. Separate receiver-backed projections decode RGB BMP or RGB/RGBA PNG, inspect pixels or crop a rectangle into a bounded PNG sink. Objects stay inside one call.

Core counts 10,000 value nodes including root and keys within 1 MiB and depth 32. Encoded frames have separate limits. Bridge rejects out-of-range JSON integer arguments and reports declared result conversion limits as completed errors. The signed Python and Rust parser projections check integer tokens before rounding or duplicate-key collapse. The last duplicate wins. Decimal and exponent forms must produce finite floats. The adapter handles conversion failures before publication. Malformed transport remains a protocol failure. Unknown outcomes stay fenced. A Direct stop after endpoint death may return unavailable. Only the actual custody receipt establishes cleanup.

A malformed archive can complete with an error while a wrong input type can be rejected before execution. A missing terminal response never authorizes replay.

Generated calls are contract-bound and use reviewed export tables. The Python guest loads selected modules; Rust compiles typed dispatch against the selected dependency. The exercised subset includes scalars, text, bytes, supported collections and scoped buffers, not general Python object/iterator/async coverage or arbitrary Rust layouts. The foreign guest owns native objects; the BEAM owner fences scope and publication. Arbitrary trusted reflection, named services, rich receiver methods, cursors, managed async and bulk/stream profiles have distinct contracts and qualification requirements.

**Extended semantic design.** Sections 1–6 retain the broader Python semantic and trust requirements. Do not infer that these activities or all result-policy modes are exposed by the current generated Guest.

## 1. One semantic transaction and one resource authority

```mermaid
flowchart TD
    Wire["Authenticated channel and lease admission"] --> Req["Validated request / fences / budget"]
    Req --> Auth["Guest namespace and resource authorization"]
    Auth --> Prep["Prepare operation and validate handles"]
    Prep --> Exec["Serial semantic effects"]
    Exec --> Stage["Encode result; stage pending exports"]
    Stage --> Frame["Validate bounded value and whole response frame"]
    Frame -->|success| Commit["Commit guest resource exports"]
    Commit --> Send["Send matching terminal outcome"]
    Frame -->|failure| Abort["Discard pending exports; handle irreversible effects"]
    Abort --> Error["Bounded completed error when deliverable"]
    Send -. delivery failure .-> Unknown["Caller delivery unknown; no replay"]
    Unknown --> Retire["Retire affected session for unresolved resource publication"]
```

The Pit binding enforces linked or leased session access. The guest owns the serial semantic lock, scopes, objects and settlement. Guest adapter preparation is performed before application effects; adapter invocation does not independently construct a wire outcome or maintain another resource table. A successful foreign operation followed by an encoding failure is not a pre-dispatch rejection. Actual response send occurs after final frame validation and guest-side commit. Commit, API-boundary publication and caller delivery are distinct. Preallocated owner-correlated operation identity allows the Endpoint to abandon unresolved publication; retire session by default. No Pool resource mirror.

## 2. Explicit trust profiles

```mermaid
flowchart LR
    Auth["Authenticated session"] --> Router["Exact versioned namespace authorization"]
    Router -->|contract_bound| Table{Approved pair and actual route?}
    Table -->|yes| Reflection["snakebridge.python/2"]
    Table -->|no| Deny
    Router -->|trusted_dynamic| Reflection
    Router -->|separate scoped authority| Resources["snakepit.resource"]
    Router -->|constrained_service| Adapter["app.name/version"]
    Router -->|unsupported / constrained reflection| Deny["Reject before import / lookup"]
    Reflection --> Guest["Guest-owned semantic execution"]
    Resources --> Guest
    Adapter --> Guest
```

`GuestRouter` checks exact namespace registration and rejects duplicates. `GuestAdapter` is a small trusted Python deployment-code protocol: `namespaces`, `prepare(name, payload)`, `invoke(prepared)`. Constrained service exposes only explicitly registered named operations; arbitrary reflective FFI and generic scope controls are disabled, with strict copied results in the initial profile. Trusted FFI exposes Python reflection for trusted callers. This is not a Python sandbox; application adapters are trusted, not untrusted uploaded code. Host-side capability matching helps routing, but a client connecting directly to the channel must face the same guest authorization. Resource controls validate request scope versus payload scope, with creation explicitly distinct.

## 3. Context result controls and literal Python semantics

| Result policy | Contract |
| --- | --- |
| `:copy` (default) | Copy supported values recursively; opaque leaves may be exported as scoped handles |
| `:strict_copy` | Copy only; opaque leaves fail without exporting handles |
| `:ref` | Export root as scoped handle, requiring authorized scope |
| materialize | Explicit copied snapshot of an existing authorized reference; does not release it |

Runtime invocation controls live in Context and are lowered into a separate operation payload field, never a reserved key inside kwargs. Context changes preserve scope and all other controls. Explicit Python kwargs are literal ordered unique string-name pairs, distinct from Context; ordinary unordered maps are a documented convenience without insertion-order preservation. Python dictionaries are ordered Python values, not neutral unordered maps. Supported types and exact values round trip; unsupported types are explicit, not silently coerced. `nil` is Python `None`; absence means omission. Generated wrappers remain `/3` for ordinary calls and `/4` for receiver-bound calls. Native descriptors are classified by actual binding semantics, not receiver spelling. Cursor-control response envelopes remain copied control data; bounds continue to apply.

## 4. Synchronous managed activity profile

```mermaid
flowchart TD
    Call["Python invocation"] --> Is{Unsupported activity object?}
    Is -->|no| Encode["Apply result policy"]
    Is -->|yes| Owned{New coroutine safe to close?}
    Owned -->|yes| Close["Close coroutine"]
    Owned -->|no| NoCancel["Do not assume ownership / cancel"]
    Close --> Fail["Completed unsupported activity error"]
    NoCancel --> Fail
```

Refusal covers identifiable unsupported awaitables, async iterators/generators and futures, including nested results; refusal does not undo earlier effects or assert activity cessation. Unrestricted trusted code may create unmanaged activity, and cannot be made globally quiescent by introspection. Unsupported managed activities are not silently exported as ordinary successful handles. Event-loop ownership, asynchronous iteration, task cancellation and concurrency profiles require their own contract; allowing `asyncio` would not by itself authorize concurrent physical admission.

## 5. Pull cursor failure is terminal after advancement

```mermaid
stateDiagram-v2
    [*] --> Live
    Live --> Advanced: next returns item
    Live --> Exhausted: StopIteration
    Live --> Invalidated: iterator error / terminal close
    Advanced --> Live: result and full frame valid; commit
    Advanced --> Invalidated: value or frame encoding fails
    Invalidated --> Cleanup: revoke route; attempt or retain cleanup
    Exhausted --> Cleanup
    Cleanup --> Closed: cleanup confirmed
    Cleanup --> Unresolved: failed / uncertain
```

Guest records irreversible advancement in the transaction. A failed value encode or `finalize(outcome)` after advancement discards pending exports, revokes the cursor and reports `cursor_item_encoding_failed` with `advanced: true`, `cursor_invalidated: true`, and cleanup status if an error can be delivered. The next pull cannot silently skip the lost item. Cleanup can itself invoke Python, fail or hang; Endpoint uses incarnation-level diagnostics and quarantine when appropriate. Failure is retained, tokens revoked, and arbitrary finalizers are not implicitly replayed; explicitly retry-safe cleanup may use bounded recovery. Managed cursors cannot escape through raw reflection while retaining managed guarantees; distinct trusted raw references have no transactional advancement promise. Final delivery loss may leave the cursor advanced even though the host lacks a result; unknown never authorizes replay. Normal exhaustion, iterator exception, encoding failure and unknown execution are distinct.

## 6. Resource routes, release and session loss

A scope has one guest resource authority and one endpoint owner association. Direct and pool calls share routing and release/close settlement. Healthy pre-dispatch close rejection leaves a scope accessible to its original owner. Confirmed close removes it. Unknown or dispatched failed cleanup quarantines the incarnation until positively resolved; a later successful explicit recovery preserves failure history. Session loss revokes local access but does not establish remote cleanup. Ownerless obligations are retained in bounded cleanup diagnostics rather than restored to a nonexistent caller. No duplicate registry, per-scope host resource mirror, automatic replay or invisible finalizer authority is introduced.

See [ownership](04_runtime_ownership_and_supervision.md), [failure boundaries](05_distribution_and_failure_boundaries.md), and the repository Python semantics and protocol guides for source-level details.

## Foundation refinement

Referenced Python module calls require an approved export table and matching actual route; receiver-bound referenced calls remain deferred. Trusted dynamic reflection is a different trust profile. See [foundations](../20261219/foundations.md).
