# Foundation freeze for RFC 002

**Scope · D-43 through D-49 · 20 December 2026**

These are design commitments for both compositions. Skeletons and contract fixtures describe intended behavior. No profile gains a support claim from this document. Start with the [Lite build](initial-build.md), then use the [release gates](20261219/acceptance.md). [Execution authority](execution-authority.md) still owns lowering, result assessment and principal attestation.

| Decision | Fixed now | Left to implementation |
|---|---|---|
| D-43 | Concurrent session, capacity, cancellation and publication | Driver internals, scheduling heuristics and grace intervals |
| D-44 | Semantic schema and binding identity | Discovery, language conversions and individual emitters |
| D-45 | One package per reusable OTP application | Release automation, versions and signing |
| D-46 | Negotiated representation and attachment lifetime | Codec choice beyond the baseline, chunk sizes and shared memory |
| D-47 | Local approval and dynamic authorization boundaries | Policy lookup process and cache design |
| D-48 | Unresolved custody isolates its recovery domain | Provider reclamation algorithms |
| D-49 | Stable client identity and incarnation fences | Restart strategy, process layout and backoff |

## D-43 · Concurrent sessions

`Executor.invoke/3` remains the public minimum. A CLI, NIF, borrowed executor or existing service can implement it directly. A serial binding can use the existing unary protocol, one admitted operation and its own publication handoff. A concurrent session uses `Core.Session.Service` and `Core.Session.Binding`. Pick the profile explicitly. Never silently downgrade. The concurrent port can carry a one-slot Python lane or several Rust lanes. Language alone says nothing about capacity.

```mermaid
sequenceDiagram
  participant C as Client
  participant A as Executing authority
  participant G as Guest
  A->>G: Authenticated offer
  G-->>A: Accept bounded profile
  C->>A: Submit A and B
  A->>G: Open A and B on eligible lanes
  A->>G: Grant A item and byte credit
  G-->>A: Data A
  C->>A: Cancel A
  A->>G: Cancel A through control reserve
  G-->>A: Acknowledge A
  G-->>A: Terminal B and cessation evidence
  A-->>C: Validated delivery B
  C->>A: Confirm B if ownership transfers
  G-->>A: Terminal A and cessation evidence
  A-->>C: Settle A once
```

- A session starts with a fresh authenticated epoch and approved release. Key each exchange by epoch, initiator and strictly increasing positive stream ID. Reserve zero for session control. Sequence independently per sender and stream. Never wrap, recycle or let late frames cross epochs. Open binds one attempt and lane. Trace IDs identify neither exchanges nor owners. Reverse initiation requires independent approval and remains disabled.
- The session driver handles nonblocking writes and reads. Pool forwards the real owner separately from the reply recipient. Bound pending decisions, queued bytes, open streams, native work and unpublished deliveries. A synchronous caller may await a reply at the edge. Control processing must remain responsive without a waiting task per stream.
- Advertise structural lane limits and an aggregate ceiling in Eligibility. Cap by the host, release, driver and peer. The pool counts reservations per target and lane. The endpoint enforces capacity, resource affinity and reentrancy on admission even if multiple pools observe identical snapshots. Busy transitions stay local. A serial member defaults to one.
- Grant additive **items and bytes** per direction. Charge payload and attachment chunks against both and against aggregate pending bytes before buffering. Zero credit pauses data. Reserve bounded, independently scheduled control capacity. Bound frame size and interleave chunks. Signal an explicit gap only on a declared lossy stream. Reject overrun, overflow, malformed sequence and duplicate terminal frames.
- Cancellation is idempotent. Acknowledgement proves receipt. Quiescence proves cessation. A terminal settles once after authority assessment. A lost possibly dispatched call stays unknown. Timeouts, owner loss and cancellation never imply rollback. Keep the slot charged until quiescence or proven isolation. Fence the smallest provably isolated lane, otherwise retire the session. Never retry implicitly.
- Publish resources with one-use delivery tokens bound to key, owner and attempt. Confirm through a message. Owner loss or failed confirmation triggers cleanup. Tokens, policies and principal attestations stay off the guest wire.

## D-44 · Schema before emission

`SnakeBridge.Compiler.Schema` defines the reviewed callable shape. Discovery and reviewed declarations feed the same OperationIR, surface selection, docs, identities, authority definitions and independent guest tables. An unsupported conversion produces an explicit diagnostic and no executable export. A declared shape alone cannot authorize or qualify a binding.

| Meaning | Required distinction |
|---|---|
| Values | Text vs bytes, sized scalars, lists, ordered named records and tagged alternatives with stable names |
| Presence and errors | Omitted field vs present optional value, Python nil vs omission, domain Result vs execution failure |
| Resource | Type, scope or session lifetime, owning domain, borrowing, mutation, consumption and release |
| Method | Typed receiver and ownership in addition to ordinary arguments. Fence before use |
| Stream | Direction, item, ordering, loss, cancellation and terminal result. Credits belong to the session |

Hash the versioned semantic projection with the operation ID under `snakebridge.interface/4`. Keep the canonical encoding `snakebridge.semantic/1`. Qualified equivalents share only the reviewed common schema. Native paths, ABI, guest layout and conversion rules pin the binding separately. Preserve Python keyword order and bounded dynamic semantics only where declared. Bounded semantic input goes through queue admission before native lowering. The selected authority checks arguments and results. No language type system enters Pit.

## D-45 · Canonical publishing graph

Each reusable library Mix project owns one OTP app and one corresponding package. Both roots depend on those same identities. Tooling workspaces and consumers stay private. Generated packages own their wrappers and depend on Runtime and Core. The [ownership graph](diagrams/02_source_graph.md) lists the apps. A source checkout uses path dependencies. A candidate must resolve those same app identities through package dependencies. No source merging, copied shared modules or dependency substitution. Gate on a detached mixed Lite and Full consumer with unique modules and private assets. Guest distributions and native artifacts have independent provenance.

## D-46 · Representation and attachments

`snakepit_session.proto` is the concurrent gRPC mapping. `snakepit_channel.proto` remains the serial mapping. Other transports may map the same session semantics to their own envelopes. Authenticate and bound the initial envelope before decoding a body. Intersect host-approved release capabilities with peer offers. Select exactly one payload codec and explicit representations, attachment kinds, limits and initiators for that epoch. Empty required intersection, invalid bounds or changed pin fails closed. A peer cannot broaden authority. `snakepit.body/3` is the copied baseline. The interface fingerprint excludes framing.

Negotiate raw binary chunks separately. Bind each ID to an exchange, type, length, owner and release rule. Reject unknown IDs, overlapping or missing offsets, excess bytes and inconsistent final lengths before exposing data. Count live bytes across streams and partial assemblies. Release once on completion, abandonment or owner loss. Retain cleanup debt on ambiguous release. Native pointers never cross the boundary. Shared mappings need separately approved locality, synchronization, revocation and lifetime. Never silently materialize or fall back to base64.

## D-47 · Static local approval and dynamic policy

A dedicated VM-bound Sub Direct Lite guest can run generated, unscoped copied calls with the local application principal and a verified installed catalog. The host approves the release, deployment, exact bindings and isolation at installation. Each attempt still checks current fence, catalog, input, route, requirements, capacity and result. The guest independently checks exports. No custom policy function is required in this case. Never accept local approval as a caller option.

Attached, shared, delegated, scoped and named-service access require explicit host authorization. Explicit trusted-dynamic Python stays separately isolated. A supplied restriction always applies. Pure bounded snapshots may decide locally. Dynamic lookups run outside the control loop against a bounded pending decision. Bind nonce, revision, request, principal, dispatch, owner, deployment, deadline and fence. Recheck before effects. Deny stale, late or failed lookups. Cleanup retains its narrow authority after revocation.

## D-48 · Recovery domains

Validate global topology first. Inventory every retained store, including an empty desired set. Lock or reconciliation ambiguity quarantines every dependent slot. A provably isolated launch failure fences only that slot. Keep unrelated stores, attached workers and pools available. Keep durable markers through restart, including a same-boot restart. Registry metadata is diagnostic. Only exclusive reconciliation with positive reclamation evidence may clear the fence. Never infer death from a missing supervisor or erase a marker to make startup pass.

## D-49 · Client continuity

Default `continuity: :pinned` binds the client to one incarnation. Opt-in `:stateless` gives a dedicated Lite client a stable logical route. Connect, authenticate, negotiate and warm asynchronously under separate bounded deadlines. Expose readiness only after all required stages. Pin each new attempt once. During replacement reject new work until authority, custody, release, catalog and profile are re-established. Never replay in-flight work. Scopes, handles, tokens, streams and attachments remain tied to the original epoch. No migration or adoption. No shared Registry or pool is required in Lite.
