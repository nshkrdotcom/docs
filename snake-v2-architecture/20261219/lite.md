# Two source compositions, one execution contract

**[D-40–42 · Execution authority, late lowering and principals](../execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](../contract-ownership.md)

This amendment sets the starter path. Choose a Mix root at dependency resolution. Never change topology with a global flag. The original product names remain the full compositions. Both reference consumers start from Lite. Nothing here changes language ABI or authorizes publishing a package.

| Layer | Starter | Full |
|---|---|---|
| Bridge | snakebridge_lite, explicit context and optional instance | snakebridge, host-selected worker or pool and job API |
| Pit | snakepit_lite, borrowed executor or pinned worker connection | snakepit, registry-resolved executor, pool, jobs, managed lifecycle and telemetry |
| Common | Bridge Runtime and guest semantics, Pit Core, optional Worker and transport modules | Same sources and type identities |

    generated function -> Bridge Runtime -> context.executor
      Either -> invoke-only backend -> copied outcome
      Lite worker -> Direct -> pinned Endpoint -> Binding -> guest
      Full worker -> Executor -> registry -> [Pool] -> Endpoint -> Binding -> guest

For persistent workers Lite owns creation, pinning, teardown and the choice of local instance. No registry, controller per call, scheduler, durable store, lifecycle reconciliation or lookup on the ordinary call path. A Sub session owner exists only for a managed child. A host starts one DynamicSupervisor and can create N independent Rust and M Python instances. Stop handles are local. Never auto-reconnect a pinned client to a replacement. A pool migration changes client acquisition and management. The invocation and result contracts stay unchanged.

Full retains explicit supervision, recovery inventory and a pool even if a particular host selects zero pools. Both worker paths share one endpoint implementation. Plain executors bypass it. Copying its fencing, scope ownership and uncertainty logic would create two incompatible answers to a lost reply. Keep one copy. Share generated functions, guest SDKs and the functional core. No dependency from either composition root to its counterpart in the same repository.

## Choose transport once

Host-local deployment selects transport, custody and executor shape. The binding implements protocol, codec and framing as a compatible unit. Avoid a Cartesian product of arbitrary codecs and wire protocols. A framed socket and stdio may reuse framing. A packet-4 Port already frames. gRPC owns its codec. CLI dispatch starts at spawn. A reviewed NIF has a separate local executor. Neither needs a synthetic session. Preserve one requirements schema. Each backend enforces admission, including the endpoint for persistent guests. An unavailable choice fails before launch and never chooses another route. Supply a binding explicitly for new protocols. Both roots use the shared endpoint option builder. The full registry supplies names and telemetry after resolution.

Add snakepit_sub for Sub-managed launches, snakepit_grpc for gRPC and snakebridge_channel for the Python guest. The Lite roots alone need no native launcher to attach to an existing guest. The reference host chooses Sub Direct by default. A Rust-only application has no gRPC or Python environment project in its required graph. The shared Runtime currently carries Python lowering and guest source as inert files. It never starts an interpreter. Compiler and observer are build inputs only.

## Decisions about Sub

| Open question | Initial decision and change trigger |
|---|---|
| Can Direct implement recoverable ownership? | No. Use volatile acquisition and explicit monitor, owner termination and confirmed cleanup. Promote only after persistent inventory, exclusive authority and reconciliation are public contracts. |
| Who proves readiness? | Sub proves OS custody. A launch-bound authenticated bootstrap proves peer identity. Require actual requested containment before releasing credentials. Recheck live authority before publishing a pin. |
| Should a surviving worker be adopted? | Default to reclaim in Full. A future explicit adoption policy needs a durable anchor, exclusive takeover, old-controller fencing, fresh guest authentication and a new epoch. Never revive scopes or replay ambiguous work. Lite refuses independent custody. |
| What about Linux descendants? | A root receipt covers a root only. A tree-demanding policy fails closed. Map stronger evidence in the adapter when available. |
| Must transport depend on process ownership? | No. Sub can eventually provide native channels. Implement them behind the same binding boundary. A transport close alone cannot free physical capacity. |

## Distributed boundary

Core owns pure admission and portable identity. A workflow trace is independent of a request, attempt, job, authority epoch and guest session. Machine-local caller PIDs, stop handles, supervisor references, secrets, monotonic timestamps and executor options cannot enter a forwarded envelope. Preserve trace and request identity across hops. Validate authority, expected epoch and finite residual budget before dispatch. Limit hop count. Match settlement against the same authority epoch, request, attempt and trace. A partition or stale reply after possible dispatch yields unknown. A new owner can issue a new route only after fencing. No transparent retries, node discovery, conversion of untrusted strings to atoms or per-call remote work for local clients.

Remote guest address and remote BEAM authority are separate choices. Lite pins only local BEAM endpoints, even for remote guests. Full retains the placement selector and can later supply an authenticated resolver. Membership, clock accounting, transport authentication and concurrent ownership transfer remain effect boundaries. No distributed mode is enabled.

## Adoption without dependency lock-in

Lite and Full are composition conveniences, not competing foreign-integration ecosystems. Keep generated calls and operation contracts independent of the selected root. A library author should not force downstream consumers to choose between mutually exclusive package families. The [ecosystem vision](../vision.md#6-distribution-and-adoption) therefore relies on a real mixed-dependency consumer, canonical app/module/asset ownership and independently selectable build and runtime closures. Measure the minimal closure separately from Full. Keep the release boundary below authoritative.

## Weld and release boundary

Keep two independent roots in each repo, and require Lite and Full to coexist in one consumer dependency graph. Each shared OTP app, module and private asset must retain one canonical source owner across both compositions. Mutually exclusive overlapping packages are rejected: two flat artifacts embedding Core or Runtime cannot coexist in one VM. Current flat Weld projections and staged dependency rewrites remain isolated Full research fixtures only and are blocked from release publication until a detached mixed consumer verifies duplicate-owner absence. No Lite dependency may be rewritten to the full snakepit package by a publication script.

Mandatory parity covers generated calls, causality, wrong peer, stale ownership, denial, deadline, lost settlement and sibling isolation. Full alone adds pool contention, registry restart, durable jobs and recovery. A missing implementation is a blocked gate. See [acceptance](acceptance.md).

## Source entry points

- [Pit Lite](https://github.com/nshkrdotcom/snakepit/tree/rfc/002-v2-architecture/core/snakepit_lite) requires Core. Its caller adds Worker and owns a DynamicSupervisor only for endpoints. [Pit Full](https://github.com/nshkrdotcom/snakepit/tree/rfc/002-v2-architecture/core/snakepit) additionally selects Managed, Pool, gRPC, SQLite and telemetry. Worker.Transport.endpoint is the common binding selection boundary.
- [Bridge Lite](https://github.com/nshkrdotcom/snakebridge/tree/rfc/002-v2-architecture/apps/snakebridge_lite) depends on Runtime and Pit Lite. [Bridge Full](https://github.com/nshkrdotcom/snakebridge/tree/rfc/002-v2-architecture/apps/snakebridge) explicitly selects Pit Full and the build and guest projects. The Python channel is independently selectable in Lite.
- The source contract consumers select Lite. Existing Full integration remains separate. Full Weld manifests enumerate only Full projects. The Bridge staging adapter translates the Full and Runtime edges to one public Pit dependency. No Lite package projection has been built.

## Generated integration dependencies

A generated surface owns its namespace and declares the canonical Runtime/Core contracts it requires. Native artifacts and build tools have separate dependency closures; hosts choose Lite, Full or a borrowed executor. See [foundations](foundations.md#5-ecosystem-distribution-and-contributions). Publication and detached coexistence remain unqualified.
