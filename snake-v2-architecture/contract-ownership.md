# Who decides what a call means and whether it can run?

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-43–49 · Foundation freeze](foundation-freeze.md)** · Dedicated local Sub Direct copied calls rely on installed catalog approval. The per-request Evidence and Grant flow below applies to dynamic authorization. Concurrent sessions use independent exchange and lane limits.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)**

[First Direct build](initial-build.md) · [Full system](full-system.md) · [Consumer gates](20261219/acceptance.md)

These five decisions apply to both compositions. The [development consumer](initial-build.md) exercises generated Python and Rust calls with linked and Independent custody. Each additional executor must demonstrate the same guarantees on its own targets.

| Question | Authority | Evidence |
|---|---|---|
| Did the attempt finish? Can its value be used? | Snakepit | Correlated receipt, local value check and physical owner state |
| Which implementation can serve the call? | Bridge compiler and deployment approver | Semantic pair, binding ID and approved artifact |
| Can this host run it? | Host composition, then executing authority | Compatible declarations followed by current facts |
| What Elixir API do consumers see? | Reviewed library plan | Public surface and actual emitted exports |
| Is this invocation allowed? | Host policy at dispatch | Exact request grant against current authority and deployment |

## D-35 · Snakepit settles each attempt once

The selected authority resolves a trusted local definition, validates the bounded input and constructs the concrete dispatch. Snakepit checks receipt correlation and uses that same definition for semantic assessment before publication or reuse. Invoke-only executors have the same responsibility. `Core.Settlement.resolve/2` correlates the returned decision and refuses unchecked generated success. Guest claims and caller options cannot supply an assessment.

| Observation | Execution status | Value and physical disposition |
|---|---|---|
| Definitive refusal before execution | `:rejected` | No user effect. Reuse still requires owner evidence. |
| Correlated success, value meets the language contract | `:completed` | `:valid` when checked. Delivery and cleanup obligations still apply. |
| Correlated guest exception | `:completed` | Preserve the guest error. Skip success-value validation. |
| Correlated success with a structurally valid value of the wrong type, or a failing checker | `:completed` | `:invalid`, `:invalid_foreign_result`, nil value, `:quarantine` |
| No trustworthy terminal after possible dispatch | `:unknown` | Quarantine. Never replay automatically. |

For example, a Rust operation declared to return a Boolean returns text after recording an effect. The caller knows execution completed. It cannot consume the text or retry the effect. A truncated reply cannot establish that same fact. `:unchecked` and `:unassessed` never authorize reuse. The physical owner alone establishes safe release. Pools and future remote routers preserve the decision.

## D-36 · Separate the operation, its interface and its native binding

Keep `Invocation.ref` before selection and `Operation.ref` on the concrete guest dispatch as the exact two-string map containing `operation_id` and `interface_id`. A deployment resolves each pair to **one** `binding_id`. Several interfaces can coexist for one operation. Reject duplicate pairs before constructing the map. A second implementation of the same pair needs another deployment selection. No implicit substitution or failover.

- Direct operations are scoped by language, origin, upstream item, projection and kind. A missing origin is local development evidence only.
- The interface pins what a caller can observe, including arguments, results, ownership, effects and failure semantics. The binding pins how the native ABI realizes it. [Exact fingerprint inputs](boundaries.md#callable-fingerprints) are versioned separately from generation and artifact digests.
- For a shared operation, a trusted build caller supplies `equivalences` by route. Each `OperationIR.Equivalence` pins a declared origin through the exact native binding ID, a qualification record, common family, item, projection, kind and semantic contract. Recompute the native pin before mapping. Reject stale or missing evidence. Neither observed text nor an advertised capability can opt into a shared family.

A Python and Rust text echo may share a pair after review of encoding, conversions, limits, errors, effects and ownership. Their bindings remain distinct. The mapping records a decision made outside the compiler. The authority needs an explicit qualified conversion for each ABI. The declaration alone cannot establish equivalence. The initial shared conversion covers only positional UTF-8 text. Requalify changed artifacts even if callable identity remains stable.

## D-37 · Compose capabilities independently

`Core.Deployment.plan/5` compares trusted declarations as data. `Direct.Profiles` provides names and defaults. Full can reuse declarations while adding scheduling and recovery. New mechanisms supply declarations and a concrete driver outside Core.

| Host chooses | Core compares |
|---|---|
| Transport | Execution shape, required custody capabilities, supported resources and value representations |
| Custody | Driver, provided capabilities and isolation |
| Operation needs | Isolation and subsets of required resources and representations |

An endpoint needs an owner or attached binding. A one-shot call needs an owner or executor. A local call may use an external or embedded engine. A Python gRPC endpoint may declare scopes and cursors. A copy-only profile rejects those needs regardless of carrier. A Rust NIF cannot satisfy external isolation. A scope-capable declaration still needs live resource authority. Unsupported drivers stay deferred.

Sub Direct owns VM-bound processes. Socket and gRPC traffic can bypass console mediation. A selected stdio profile explicitly requires bounded console service. Independent stdio adds a Managed intent record and explicit SubInd client. The host owns fencing and recovery policy. See [custody](20261219/custody.md).

## D-38 · Approve the Elixir surface separately

`Surface.review(plan).libraries` exposes `public_api` and its review digest. Each ordered row fixes the source route, module, function, arity including context, argument convention, return convention and error form. Pin the complete list per selection in the manifest. Compare the emitted inventory with the plan. A changed route, unsupported convention, missing row or unexpected export blocks publication. Review typespecs and rendered docs alongside this list.

Python defaults to `Math.isqrt(ctx, [144], %{})` even after discovery learns the exact signature. Approving `positional` with arity two permits `Math.isqrt(ctx, 144)` for a single fixed required signature. Loss of that evidence blocks the projection. Rust uses positional arguments. Both return an outcome with structured errors. Keep preferred and full selections separately reviewed. A new observation may require semantic review without changing caller syntax. A wrapper rename needs public review even when the semantic pair survives.

## D-39 · Generated connections start contract-bound

1. Stage an authenticated deployment and its unique pair-to-binding index. Python requires the matching `snakebridge.python.exports/2` table. Rust links its generated static exports. A managed Python client supplies an absolute `export_table` path. An attached server must already have the approved table.
2. Use `:contract_bound` by default. For dynamic authorization the host policy checks the actual route, arguments, scope, constraints and caller. `Evidence.bindings` comes from the approved deployment. `Grant.access.binding_id` must match that selection and the grant binds this request, deployment and current service epoch or worker fence. Compatibility approval alone cannot mint that grant.
3. At dispatch check current facts, capacity and ownership again. The guest checks the actual export and route before executing. Reject missing references, wrong bindings, unsupported generated receivers and mismatched releases. No widening on failure.
4. For trusted raw Python use a separately launched `:trusted_dynamic` connection with no export table. Named `constrained_service` adapters are a separate guest profile. Neither mode is an automatic fallback. Python reflection requires a trusted workload.
5. Scope creation needs control authority. Cleanup uses the dedicated control API and current owner and resource fences, including after ordinary invocation is revoked. A caller cannot gain cleanup privileges by choosing a payload name.

See the [acceptance contracts](20261219/acceptance.md) for the minimal observations that distinguish these cases. No extra OS and transport cross-product is required for pure planner decisions.
