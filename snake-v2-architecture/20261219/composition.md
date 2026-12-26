# Direct deployments and generated library surfaces

> **Status:** original December 19 design amendment with current-source corrections. See the [current source baseline](../current-state.md) for the latest inspected implementation and qualification boundaries; retain the design targets beyond that subset.


**[D-35 through D-39 · Settlement, bindings, composition, public API and admission](../contract-ownership.md)**

The [first build matrix](../initial-build.md) selects the mandatory routes from the consumer options below. Greenfield. No prior artifacts, session formats or language ABIs need migration.

## One library declaration, two outputs

A project declares a language, package, Elixir namespace and resolved build inputs for each dependency. The preferred surface is the default. A build acquires observations in isolation, selects exports, emits clients and guest dispatch, and records the coverage report and deployable release. Clients and backends agree on interface identity. External guests verify the deployed interface. See [the review protocol](generation.md). Many libraries may share a release. Multiple independent instances may run the same release. A context selects an executor and target explicitly. Only persistent deployments pin a worker.

| Mode | Python | Rust |
|---|---|---|
| preferred | Explicit allowlist first, otherwise package root __all__ or documented public root callables | Explicit allowlist first, otherwise visible crate root exports including public reexports in the resolved graph |
| full | All public routes in the approved module inventory, including supported methods | All public routes in the approved target and feature graph |

Preferred means a reviewable convention. A library can expose everything at its root. Bound selection and require explicit narrowing when ambiguous. Never silently widen on an empty result. Full means account for every candidate, including failures, unsupported shapes and aliases. Fail explicitly on name conflicts. Report coverage separately from generated exports. An empty inventory cannot establish full coverage. A syntax observer alone cannot resolve Rust reexports, macros or cfg. Require a pinned resolved inventory before claiming complete package discovery. Never recursively import arbitrary Python modules on an application startup path.

Documentation is an output of each emitter. Emit visible module docs and function docs with source identity, signature or shape, return semantics and upstream prose where licensed. Quote source as data. Group by library and module. Keep preferred and full builds in separate trees. Compile the selected tree in the consumer and run [ExDoc](https://hexdocs.pm/ex_doc/readme.html) there. Keep code, docs, coverage and release metadata together. Missing descriptions receive a generated contract. Never emit a callable stub for an unsupported function.

## Ownership and routes

SnakeBridge owns observation, language semantics and launch preparation. Snakepit owns authority, neutral guest SDKs, bindings and process-provider adapters. The generated context is independent of placement.

| Route | Default custody and semantics |
|---|---|
| Local framed stdio | Default for both languages. Reserve stdout for PG2 and drain bounded diagnostics separately. |
| gRPC (future) | Standalone attached client needs a compatible service; its protocol 1 is distinct from PG2. A unified managed guest profile requires separate qualification. |
| Authenticated socket | Explicit carrier with peer and session checks. |
| CLI | One Sub session per attempt, declared argv codec, independent output bounds and exit mapping. Dispatch may occur at spawn. No live objects |
| Embedded | Pythonx requires explicit trusted selection. A Rust NIF requires separate qualification. |

No universal handshake for CLI or embedded execution. No shared dynamic atom registry. One persistent worker instance owns one supervised session, isolated credentials, budget, queues and endpoint. Connect one release repeatedly for N independent sessions. Mix languages by composing instances in the host supervisor. A failed start cannot rebind an existing context. Select a pool through a separately created context when needed. Per-instance start, drain, pin and stop are then replaced by pool management, while generated calls stay identical. Deferred effects return a Core.Error with code :not_implemented and a stable feature label. Never fall back to another route.

## Identity and recovery

Core.Trace.trace_id correlates a workflow. Generated IDs follow [W3C Trace Context](https://www.w3.org/TR/trace-context/) widths, 16 random bytes for trace and 8 for span, nonzero lowercase hex. Allocate at effect boundaries. One top-level invocation starts a fresh trace unless explicitly given a parent. Nested calls preserve trace ID and record parent span. Request ID identifies intent, attempt ID one dispatch. Neither grants permission nor implies deduplication. Retain all four in failure and success records, guest diagnostics and durable submission metadata. A job ID, submission key, release digest and worker fence have different lifetimes. Never encode PIDs, references, secrets or BEAM cookies in these fields.

Placement stays local. Future routing carries an explicit authority and epoch, opaque node label, remaining budget and portable request. Resolve the owner through host-controlled membership. Local monotonic deadlines never cross nodes. Deduct elapsed time, reject stale epochs, verify replies against request and attempt. Partition after possible dispatch means unknown. No transparent replay, automatic failover, remote PID serialization or arbitrary node-name atom creation.

Sub Independent is a separate source application; each deployment supplies private namespace/storage. Its plan produces a recovery anchor and separate launch bytes. Before prepare, persist the anchor under exclusive authority (namespace, session, incarnation, operation ID, digest, artifact and claim bounds). The current private `Snakepit.Managed.Intent` record deliberately retains the exact START bytes (base64), claim, TTL, containment, deployment and release alongside the anchor. Protect this operator-owned record as sensitive recovery material; never expose the launch bytes as public metadata or diagnostics. The record is exclusive, bounded and synced before prepare, with synced terminal proof before forgetting local custody. Reconcile uncertain prepare/start by the same identity. A successful controller takeover must still fence the application session. Default recovery reclaims before replacement. Adoption requires independent proof of controller transfer, rotated credentials, approved release and new endpoint fence. No resumption of BEAM scopes. A surviving analysis worker can be eligible while an observer stays VM-bound. See [custody](custody.md).

## Integration economics and distribution

See the [ecosystem vision](../vision.md#6-distribution-and-adoption). A consumer should contribute a library declaration, reviewed selection, native semantic mappings and qualification fixtures rather than maintain a bespoke bridge stack. Keep generated documentation and coverage associated with the immutable artifact. Preserve upstream licenses and attribution, exact dependency and build evidence, and profile-specific limitations. Discovery, compilation, qualification and host approval remain separate facts. Upgrading one dependency or adding a library must not change unrelated callable identities, bypass deployment review or silently replace live resources.

## Rust source ownership

Keep Bridge-owned observer and guest SDK in one Cargo workspace. Generated hosts belong to consumer workspaces with their own Cargo.lock, toolchain, target and feature pins. Use the published package and normal Cargo resolution first. For an audited local patch, import pristine normalized package sources with provenance, license, notices, checksum, commit and reason under vendor, then commit changes separately. Prefer Cargo patch or path dependencies at the consuming workspace root. Reserve [cargo vendor](https://doc.rust-lang.org/cargo/commands/cargo-vendor.html) source replacement for offline closures. Keep generated files and signed runtime copies outside vendor and Cargo target. No ecosystem-wide checkout of user crates.

## Current scope

The source consumer runs real generated clients over framed standard streams. The default linked client needs no managed service. Independent custody adds the intent store and SubInd, with TLS on the controller for an agent route. The [current examples](../initial-build.md#choose-custody) exercise all three choices. Detached local consumers have passed on both hosts. Public package registry publication is outside the current development scope; additional carriers require separate qualification.

## Source entry points

- [SnakeBridge generation and clients](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/multilingual.md) expose `mix snakebridge.bind libraries.json generated` and optional `--full`. Use a fresh output directory. The manifest can point at recorded inventories. Approved live Python observation is bounded by POSIX process-group or native Windows Job containment; recorded inventories remain an explicit alternative. Rust handles simple public free functions in a supplied module. Package discovery and publication are separate work.
- [Snakepit Direct](https://github.com/nshkrdotcom/snakepit/blob/main/guides/direct.md) provides the stdio endpoint and custody binding. Start a generated client with `SnakeBridge.Direct.start_link/1`, wait with `await_ready/2`, obtain a pinned context with `context/1` and check the proof from `stop/1`.
- [Independent execution](custody.md) adds persistent launch intent, lease renewal and reclaim. Choose local custody or a native agent explicitly. The local controller retains execution authority. Live adoption remains outside this profile.

The current Rust guest SDK dispatches over per-operation `(operation_id, interface_id)` export entries, so adding an unrelated export or renaming an Elixir wrapper does not invalidate existing operation contracts. Host admission verifies trusted deployment evidence, isolation and an explicit operation grant rather than trusting peer capability advertisements. Use the [workspace](https://github.com/nshkrdotcom/snakebridge/tree/main/native) for observer and SDK sources. Use the committed workspace and guest lockfiles.

Generated packages have independent source and native artifact closures. Explicit frontend adapters and canonical runtime ownership preserve composability; [foundations](foundations.md) defines the design-only manifest and unresolved publication gates.
