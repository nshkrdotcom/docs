# Configuration standard — Snakepit and SnakeBridge

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)**

Both products use the configuration ownership, resolution and lifetime rules in this document.

[Architecture](README.md) · [D-03](decisions.md#d-03-centralized-explicit-configuration)

Signed 64-bit integers and floats cost eight logical bytes each, booleans one, null zero. Strings and keys cost their UTF-8 length. Decimal wire spelling does not change the signed charge. Wider integers retain their decimal cost only where the portable control contract permits them. The copied JSON profile rejects them. Encoded frame size is a separate limit.

## Example configuration

In the Bridge examples, pass `independent CONFIG` or `both CONFIG` to the runner. It sets `SNAKEBRIDGE_EXAMPLE_CUSTODY` for the child VM. Only `examples/config/runtime.exs` reads that path and supplies `:snakebridge_examples` with the selected settings. Linked execution needs no custody file. Keep local namespace and controller records private and preserve them across recovery. See [custody selection](initial-build.md#choose-custody).

## 1. Configuration contract

Both products use one configuration convention: **explicit inputs → owning definition/default → validated immutable resolved configuration → effects**. Each product has a canonical configuration entry surface and reference guide. Internally, the component that owns a setting owns its pure definition, validation and default. The public composition gathers those definitions without copying their defaults or making leaf projects depend on composition. A leaf used directly goes through the same owning resolver. This is centralized policy, not a central state process.

Use ordinary Elixir structs, types and pure functions; `Runtime.Ref`, `Context`, `Env.Spec`, `Env.Resolution`, provider and compiler options remain useful. A small product-level `Config` entry point/index is a recommended implementation convention, not a requirement to add a new Mix project or replace every existing struct. Both products expose consistent discoverability and validation semantics, with names suited to their domains. Python CLI/guest config is the same convention implemented in Python, not an Elixir-specific dependency. Do not introduce a general schema DSL, a configuration server, dynamic global mutable defaults, or a second configuration framework.

## 2. Resolution and precedence

| Level | Rule |
|---|---|
| Owning schema defaults | Applied once for absent optional fields. Required choices (interpreter, lifecycle provider, remote credentials, topology identities where needed) are not guessed. |
| Explicit host configuration | Host constructs declared configuration and passes it at startup, context construction, provider selection or build invocation. Host may read `config/runtime.exs` or a trusted explicit file at that boundary. No library discovery of hidden defaults. |
| Explicit narrower overrides | Only documented fields may be overridden at their narrower boundary, e.g. per-worker profile, per-call duration/result policy. Validate again and enforce enclosing security/limit constraints. |
| Derived values and negotiated limits | Computed from resolved inputs, actual platform/dependency constraints and negotiated capabilities; not user overrides of identity, authority or peer evidence. Effective bounds cannot exceed a hard limit; reject incompatible values instead of silently weakening trust. |

For a particular field, documented explicit override wins over the explicit parent setting where inheritance is part of the schema; otherwise the owner default applies. No arbitrary recursive merging. Required fields must be supplied at the appropriate scope. Distinguish absent, explicit `nil`, false and empty collection; reject `nil` unless supported. Reject duplicate keyword keys, unknown keys and incompatible combinations. Collection merge/replacement is specified per field; default to replacement, never merge credentials or approval lists implicitly. Per-call options cannot loosen authority, trust, resource limit, or approval policy inherited from the instance. Time budget is consumed, not reset at each layer.

Resolution is pure where possible; interpreter discovery, credential loading, filesystem evidence, deployment verification and preparation remain explicit separate effects. Constructors return structured errors at the boundary; child startup may translate errors into ordinary OTP child start errors. No partially admitted topology because some validation ran only after workers launched. Validate the resolved topology and recovery declarations before effects. Validate genuine external facts at the appropriate effect boundary. Distinguish `invalid_config`, missing prerequisite, incompatible contract and failed external operation in diagnostics.

## 3. Where settings live

| Product / owner | Owns |
|---|---|
| Pit composition | Runtime identity, Registry names, topology, references to configured worker/pool/store/provider definitions, host telemetry wiring. Explicit topology selection. |
| Pit Core | Pure request/value/requirements constraints, invocation data defaults shared by direct/pool paths where semantically identical. No I/O or application config lookup. |
| Pit Worker | Endpoint admission/budget/scope limits, recovery policy, warmup, drain and cleanup policy; Lifecycle and provider own custody/command limits and proof settings. |
| Pit Pool | Local queue/reservation limits, policy and observation/selection options; no independent physical or semantic policy. |
| Future Pit gRPC | Host binding/authentication inputs, lease and frame bounds, supported contract profiles. Account for host-wide driver limit. |
| Bridge Runtime | Context/executor selection, invocation budgets, result policy, ordered Python semantics, per-operation contract lowering and managed resource controls. Guest semantic policy defined at its actual owner. |
| Bridge Env | `Spec`, provider-specific options, resolution and preparation, child environment/import policy and evidence. Host selects approval policy. |
| Bridge Compiler | Plan/selection/namespace/missing/stub policy, identity and canonical serialization. Pure options, no host scanning. |
| Bridge Observer | Acquisition/process bounds and explicit Build publication inputs; sole owner of observer CLI defaults and asset selection. |
| Bridge composition | Prepare the language environment and handler. Pit validates the selected binding, authority, lease policy and ingress bounds. |

A setting with a host and guest counterpart is not two independently chosen defaults for one negotiated fact. Choose one canonical default for shared policy and have the other side consume explicit resolved input or negotiate its own independently enforced ceiling. Independent Python launch may use its own documented default; Elixir launcher passes resolved values explicitly rather than depending on CLI coincidence. Do not overwrite remote guest policy in a host Context.

## 4. Default and alternative policy

The following policy defaults govern the proposed broader profiles; use the current source table below for the generated path. Alternative policies are exposed only by a supporting qualified profile.

| Concern | Default | Allowed alternative and guard |
|---|---|---|
| Unresolved incarnation | Verified replacement | Positively verified same-incarnation recovery; clean handoff when proven. No unchecked reconnect mode. |
| Unresolved resource publication | Retire affected session | Future recover/abandon or durable acceptance when implemented. A recovery ledger is outside the initial profile. |
| Arbitrary user finalizer | No implicit replay | Explicitly retry-safe cleanup type with bounded retry and positive resolution. Not a global retry-any-Python flag. |
| Owned readiness | Mandatory launch-to-peer proof | Equivalent provider/binding proof; never an off switch. |
| Durable records | Current supported version; compatible reader support | Qualified pinned contract or explicit migration, not permissive unknown-record reading. |
| Python results/activity | Faithful managed copied values/refs; serial, reject unsupported managed activity | Strict copy, reference, explicit raw trusted FFI; other qualified activity profiles independently. |
| Pool sharing | Disjoint | Explicit sharing opt-in; Endpoint still authoritative. |
| Scope drain | Wait with finite budget | Explicit close/invalidate policies, preserving cleanup truth. |
| Environment and security | Explicit interpreter/provider, TLS for remote, no implicit install | Explicit bundled/installed distribution; explicit development loopback exception; approved alternative environments. |
| Build | Strict required selection and namespace validation | Explicit optional omission / unverified stub policy. |

Do not conflate defaults at different APIs. Pit `Request` owns the shared invocation default of 5,000 ms and maximum of 86,400,000 ms. Bridge Context uses the same 5,000 ms default; distinct product conveniences are legitimate when Bridge forwards the explicit remaining duration rather than resetting it. Numeric defaults are policy values, not performance claims. Every public setting has a documented owner, unit, type, range, precedence, lifetime, redaction rule and ceiling relationship. Require positive bounded integers where appropriate; no magic `0`/`nil`/infinity without explicit semantics.

## 5. Lifetimes and secrets

- Startup config is immutable per instance. Construct two runtimes with different names, topology, limits and policy; neither can read the other's settings. A config change creates an explicit replacement/reconfiguration operation with lifecycle effects, not background mutation. Do not promise hot reload. Host desired topology/withdrawal is reapplied before admission on restart; transient drain/exclusion is instance-local. Durable custody records are operational facts, not desired config.
- Context is an immutable per-call policy input with derived fresh invocation span and consumed budget. Deployment approvals and grants are checked at dispatch by host admission policy against current authority (service epoch or worker fence) and deployment evidence. On policy change that demands revocation, withdraw affected grants so stale approvals cannot authorize execution.
- CLI args and trusted config files are explicit inputs to the same owner validation. Host-wide OTP configuration is reserved for actual dependency-wide settings (e.g. native gRPC driver max message length). Standard Mix/Hex/PATH/HOME/TMPDIR semantics remain separate; child-only environment overrides belong to external processes. No Snake-specific OS selectors or global `Application.get_env` lookups in leaf components. No interpreter fallback, shell activation, or package installation on startup/compile.
- Credential files and explicit secret references are allowed. Keep credential values out of manifests, config inspection, exceptions, Telemetry, OTP crash status and process command lines. Validate presence/permissions at the effect boundary. Do not log raw request/payload or provider command output that contains secrets. Redacted resolved-config introspection is read-only and safe; it may report source/precedence of a value, not sensitive bytes.

## 6. Acceptance

The owner-specific resolver tests cover missing/unknown/duplicate keys, type/units, nil versus absent, defaults versus explicit values, nested replacement, hard bounds, invalid cross-field combinations and redaction. A leaf and the product composition resolve identical options to identical semantic config. Host and Python standalone launch use documented equivalent effective policy, enforce negotiated bounds and fail on unsupported combinations. Test two distinct runtime instances, reconfiguration/restart, Context and Env/Compiler input isolation, and absence of custom env/global reads. Audit all remaining `Keyword.get`, struct defaults, Python CLI defaults and direct entry paths: local derived fallback is acceptable only if it delegates to the owning definition or is demonstrably unrelated to policy.

The owning definitions and conformance cases establish this contract without an abstract configuration platform.

## Current generated profile — owning inputs

| Owner | Actual default / selection |
| --- | --- |
| Bridge Context and Core Request | 5,000 ms duration; 1–86,400,000 ms; `result_policy: :copy`; explicit executor. |
| Bridge Direct | Explicit profile and custody; `channel: :stdio` default, optional verified local helper; Full requires `pool: false`. |
| Launch | Exact six-field profile and schema-1 manifest pin; local trusted installation binding or approved remote profile. |
| Guest | One serial ordinary slot, 10 s startup deadline; linked null TTL, no renewals. |
| Independent adapter | Private record and namespace, explicit target containment; `lease_ms` defaults to 30,000 (3,000–300,000), `reserve_ms` defaults to 500 and must be positive and smaller than the TTL. Local or approved agent route; one invocation budget plus reserve must fit strictly within one conservative joint grant. |
| Fixed-member Pool | Explicit ready members; one coordinator and bounded queue/reservations. |
| Observer | Explicit acquisition inputs; default timeout 10,000 ms and output cap 1 MiB. |

These controls are not interchangeable with generic attached Endpoint options or future attached gRPC defaults. See [source baseline](current-state.md) and repository owning definitions.

## 7. Initial parameter defaults and constraints

This table retains the broader attached / managed design envelope. The source-specific serial Guest defaults above take precedence for Linked Direct; do not treat the remaining design defaults as accepted current Guest options.

| Setting / owner | Default or required input | Bound and lifetime |
| --- | --- | --- |
| Core invocation duration | 5,000 ms | Positive; at most 86,400,000 ms. One consumed budget for the complete invocation. |
| Bridge Context invocation duration | 5,000 ms | Explicitly forwarded into Core; does not restart at a lower layer. |
| Endpoint scope count | 1,024 | Per endpoint; refuse additional creation when full; no live eviction. |
| Endpoint warmup and drain | 30,000 ms each | Separate finite administrative budgets, not new call budgets. |
| Pool active reservations | Member count | Local accounting only; endpoint remains physical admission authority. |
| Pool queue | 128 | Bounded waiting; explicit queue policy may refuse work. |
| gRPC readiness | 5,000 ms | 1–30,000 ms; separate from invocation and lease. |
| Session lease | 30,000 ms | 300–300,000 ms; host and guest must agree on effective value. |
| Serial PG2 frame | 8,388,608 body bytes | Total 8,388,612 including the first length word; 7 MiB encoded JSON cap within the body. |
| Attached gRPC frame | 8,388,608 | 4,096–8,388,608 including five-byte gRPC prefix and protobuf overhead. |
| Host gRPC driver | Explicit host-wide setting | Driver supports frame minus prefix; no greater than 67,108,864 bytes in the selected profile. |
| Guest RPC concurrency | 32 | 2–128; ingress capacity, not concurrent semantic admission. |
| Alternative Systemd design: recovery inventory | 1,024 records | Active unresolved intents bounded; only positively retired records removed. |
| Alternative Systemd design: reconciliation | 60,000 ms | Separate bounded provider command/reconciliation policy. |
| Observer acquisition | 10,000 ms; 1,048,576 output bytes | Bounded child process and recorded output; distinct from execution budget. |
| Guest distribution / trust | Bundled / trusted FFI | Installed and constrained service profiles explicitly selected; remote TLS mandatory. |
| Environment | Explicit interpreter or Resolution | Child-only overrides; no ambient import-affecting fallback. |
| Compiler / Build | Explicit namespace and reserved module inventory | Immutable per generation; no ambient application scan. |

These parameter definitions establish the starting profile; implementation-specific public options must declare any additional constraints at their owning boundary. No independent host/guest defaults may disagree on one negotiated fact. See [wire protocol](diagrams/10_wire_and_compatibility.md) for effective bounds and [conformance](qualification.md) for required validation.

## Durable worker configuration

[Decision status](local-jobs.md) distinguishes durable acceptance from execution and settlement.

Configure a private store, trusted principal mapping, registered runner, claim limits and retention for [Jobs](local-jobs.md). Ordinary invocations require no store.

## Trust and frontend selection

The host selects worker `admission_mode` (`:contract_bound` by default with a required admission policy, `:trusted_dynamic` only by explicit opt-in). Install a verified catalog for generated calls. The policy receives the semantic request, current authority and access including the attested principal and concrete dispatch. It returns trusted deployment evidence and an exact grant covering that access. A nil ref cannot switch modes. The host also supplies any runtime ABI adapters through an explicit finite `frontends` context map. Neither setting is derived from foreign package metadata. See [foundations](20261219/foundations.md#2-execution-identity-is-not-authorization).
