# Execution, value and cross-language contracts

## One owner for each contract

| Contract | Authoritative source | Change/compatibility owner |
| --- | --- | --- |
| Route, scope, handle, request/outcome, stable diagnostics and limits | Snakepit `lib/snakepit/contract.ex` | Snakepit; consumers cannot reinterpret a route or outcome. |
| Inert values and resource traversal | Snakepit `value.ex`, `value/wire.ex`, `priv/python/snakepit_guest` | Snakepit; one canonical vector set in `priv/contract`. |
| gRPC execution envelope | Snakepit `priv/proto/snakepit_v1.proto` and adjacent README | Snakepit; generator/runtime versions must be qualified together. |
| Compiler semantic IR and frontend contract | SnakeBridge `compiler/ir.ex`, `compiler/frontend.ex` | SnakeBridge; does not depend on a live runtime. |
| Python operation/extension meaning | SnakeBridge `python.ex` and `priv/snakebridge/python/snakebridge_guest` | SnakeBridge, coordinated across its host and guest halves. |
| Provider/model/media/application meanings | Consuming domain | No duplication in either Snake repository. |

There are separate compatibility axes: execution contract version, tagged value codec version, dialect ABI version, compiler IR/emitter identity and environment/library identity. A shared version string for the two Hex artifacts is a release policy for this draft, not proof of those compatibilities. The first products use `1.0.0-dev.0`; this is a local design identifier, not a statement that such Hex releases exist.

An installed Bridge guest imports Snakepit's installed SDK. It never contains a copied decoder or protocol file. Test-only JavaScript implements the canonical value representation independently to falsify language assumptions. Generated Elixir wrappers call a small Bridge facade, not gRPC-generated modules. The scheduler sees the neutral Operation and mandatory negotiated dialect/version, plus optional capability requirements; it does not parse Python kwargs, resolve descriptors or inspect compiler IR.

## Independent axes, one first production tuple

| Axis | Initial contract/profile | Explicitly outside initial support |
| --- | --- | --- |
| Guest semantics | Python dialect v1, serial CPython execution with scoped object table | Julia/Rust/JS production dialects, native tensor compilation. |
| Lifetime/execution | Owned systemd transient service, one physical execution slot, verified cgroup cessation | Attach-only external services, arbitrary subprocess fallback, NIF interpreter, distributed jobs. |
| Communication | Host-initiated bidirectional gRPC stream over private Unix socket | Public service endpoint, unauthenticated TCP, automatic channel replay. |
| Representation | Versioned tagged copied values in the neutral envelope | Pickle, arbitrary term decoding, repr as a stable value, generic protobuf Any. |
| Bulk data | Bounded inline bytes or opaque scoped handles | Shared memory, DLPack, Arrow/device pointers advertised as transferable/zero-copy. |

These are semantic seams, not five plugin registries, packages or manager processes. A supported tuple has joint conformance: a fast language adapter cannot compensate for a transport without bounded control delivery, and a transport supporting callbacks cannot authorize re-entry that the execution profile cannot support. The public profile currently refuses effects. The two-by-two probe matrix exercises the language and communication seams only. [Source: `attachment::0002(8).md`, independence and validation requirements; `snake20261128.zip::snake/historical_designs/06_alternative_runtimes_and_distribution/ferrousbridge/02_a_transport_behaviour_design.md`.]

## Values and identity

The code's value algebra distinguishes UTF-8 text, raw bytes, integers, finite floats, null, booleans, lists, string-keyed maps, scoped handles and namespaced extensions. Missing map keys represent omission; explicit null is an actual value. Unknown observation/type information belongs to compiler metadata, not a magic runtime null. Integers cross runtimes without conversion through IEEE-754 double; canonical fixtures include values above JavaScript's exact-number range. All bounds apply to both directions.

Every user map has an explicit wire tag. A map containing `__type__`, `id`, `route` or any reserved-looking key stays a map. Only the outer canonical representation invokes handle/extension interpretation. Namespaced extensions are inert to Snakepit but structurally validated and traversed for embedded handles. An unsupported Python value namespace/version rejects argument conversion before target dispatch. The compiler separately validates namespaced type extensions and reports its own diagnostics. Python extensions cover tuples, non-string-key dictionaries, sets/frozensets and non-finite floats; their materialization rules belong to Bridge.

Identifiers are bounded UTF-8 strings with distinct meanings. Authority locates a runtime owner; pool selects capacity; epoch fences one coordinator cohort; slot names capacity; generation names a physical incarnation; scope names an owned lifetime; handle ID names a guest-table entry; request ID names a live submission; attempt names a dispatch. None is an authentication credential. A full handle can be logged or transported as data without becoming usable elsewhere. It is always checked at its owning runtime and again by the guest against the real table.

The local resolver accepts only a local server and its own authority/epoch. No PID, monitor reference, Port, node-local atom or absolute monotonic timestamp appears in a portable handle or wire request. The asynchronous client Ticket is deliberately a different, local-only object carrying a caller PID/alias and local deadline; the value codec rejects it. A future remote endpoint requires its own authentication and authorization, conversion of remaining budgets, partition semantics and verified local resource ownership. Serialization alone grants neither migration nor ownership transfer. A remote partition produces unknown execution; it does not prove a guest disappeared.

## Protocol state and terminality

The normative protobuf schema has one `Connect` stream and a finite set of control/data frames. At connection start, the host sends Hello for the exact launch. Ready is accepted only after credentials, environment, versions, limits, supported dialects and physical slot count match. Unsupported required capabilities reject activation. A connected socket is not a ready worker. No request is sent during startup/reconciliation or after retirement.

Every operational frame carries the immutable route, and request-related frames carry the attempt. Exactly one terminal receipt settles a live matching request. Terminal means the handler ceased and no later data frames for that attempt are legal. It does not claim rollback, absence of external effects or destruction of every scope resource. A guest exception is a completed outcome with bounded identity/message/details. Unknown wire error names remain strings or map to a fixed generic host diagnostic; they cannot create atoms or runtime exception modules.

A protocol violation on the currently authenticated channel, an excess frame, broken ordering, invalid result or lost channel makes an outstanding dispatch uncertain and retires that incarnation. The coordinator ignores a late event from an older route or attempt. Such an event cannot retire a replacement or release its lease. The decoder must reject invalid shape/size before unsafe allocation or language invocation. Gzip/decompression and protobuf limits are part of actual channel qualification. Unknown protobuf fields may be safely ignored only under the explicitly accepted contract version; absent/unknown `oneof` variants are errors.

## Streams

Streams use the same admission and lease as unary requests. They are not a second checkout implementation. The pure stream model specifies bounded frame/byte windows and terminal ordering; the external streaming facade remains unavailable. Protocol sequencing is per attempt: data sequence starts at one, is contiguous, never wraps, and precedes one terminal carrying the last sequence. A duplicate or late frame cannot reopen a terminal stream.

The receiver grants an absolute window and acknowledges cumulative application consumption. Duplicate/older credits cannot increase the window accidentally. Producer and receiver each enforce outstanding frame count and encoded payload bytes; an item larger than the configured byte window fails explicitly. Data queues never consume the reserved bounded control/terminal allowance. HTTP/2 flow control is additional pressure, not proof the application has consumed an event. A paused or abandoned consumer retains the physical lease until completion or verified retirement. Owner death, slow-consumer deadline, callback failure and malformed stream terminal all use the ordinary retirement path.

Push streaming and pull iteration have different lifetimes. A live push stream holds a request/lease. An idle pull cursor holds a guest resource while each `next` is a separate serial request. There is no automatic Enumerable integration in v1: its hidden finalization/partial-take semantics are not inferred. Explicit next/close makes resume and abandonment observable. The same live Python iterator re-exported within one scope uses the same token. A different scope cannot claim it while that registration is live, so closure by one scope cannot invalidate another scope’s cursor. This removes the historical dual-mode scheduling/terminality divergence. [Sources: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md`, F14–F15; `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/06-findings.md`, R-10–R-11.]

## Callbacks

A callback is a scoped, revocable host capability. Registration resolves and verifies the creator-owned scope but need not bind an unused scope to a worker. It has a finite registration count and invocation budget and is never a serialized BEAM function. The first actual request still performs atomic worker binding. Only after that admission may the lowering/channel publish the registration token to that guest as an adapter-owned callback proxy. A guest invocation must match the active causal attempt, exact newly bound scope/route, registration and fresh invocation ID. The host runs the function in a bounded supervised task, using the minimum of parent remainder and supplied remaining budget. Completion/error uses the same causal token; malformed/duplicate/late results cannot free a different callback or request.

The initial policy rejects synchronous callback re-entry into the same Runtime, including another pool in it, to avoid wait cycles through held foreign leases. A future allowed policy needs an explicit wait-for/credit argument and tests; it is not enabled by adding a second worker. A retained callback registration can be used by later valid requests in the same live scope, never as an unsolicited autonomous invocation. Close revokes new authority and drains or cancels existing tasks. Host callback effects may also be uncertain after timeout; process death is not compensation.

The typed registration/invocation contract and explicit unavailable public entrypoints are present; actual task/stream routing and guest callback adapters are unimplemented. Neither a fn-shaped placeholder nor a local test callback is advertised as cross-language support.

## Bulk values, privacy and errors

An exported buffer would require owner, generation, scope, byte size, representation, locality, access mode, synchronization, import/export and release semantics. Until that separate capability is qualified, oversized inline data is rejected and native buffers remain opaque local handles. DLPack/Arrow format support alone establishes none of these guarantees. No buffer process/store is created without a measured consumer.

The designed observation surface consists of bounded counts, durations, categorized outcomes and identity-safe correlations. The skeleton exposes structured outcomes. Runtime telemetry emission, counts, durations and exporters remain unimplemented. Credentials, payload dumps and automatic traceback emission are excluded from the default observation contract. Consumers choose redaction/export policy. Debug inspection of a handle displays inert identity; it cannot call foreign `repr`, trigger remote I/O or revive the resource. Error category and completion status are separate: an application error can be completed, and an unavailable coordinator after submit can mean unknown.
