# Configuration standard — Snakepit and SnakeBridge

**Normative configuration standard.** The current working trees contain selected resolver and validation improvements, but the complete ownership inventory and resolution model remain open. The current values below are source observations, not new defaults selected by this edition. See [implementation status](implementation-status.md#2-contract-by-contract-reconciliation).

[Architecture](README.md) · [D-03](decisions.md#d-03-explicit-configuration-as-a-subtractive-rule)

## 1. Selected contract

Both products use one configuration convention: **explicit inputs → owning definition/default → validated immutable resolved configuration → effects**. Each product has a canonical configuration entry surface and reference guide. Internally, the component that owns a setting owns its pure definition, validation and default. The public composition gathers those definitions without copying their defaults or making leaf projects depend on composition. A leaf used directly goes through the same owning resolver. This is centralized policy, not a central state process.

Use ordinary Elixir structs, types and pure functions; existing `Runtime.Ref`, `Context`, `Env.Spec`, `Env.Resolution`, provider and compiler options remain useful. A small product-level `Config` entry point/index is a recommended implementation convention, not a requirement to add a new Mix project or replace every existing struct. Both products expose consistent discoverability and validation semantics, with names suited to their domains. Python CLI/guest config is the same convention implemented in Python, not an Elixir-specific dependency. Do not introduce a general schema DSL, a configuration server, dynamic global mutable defaults, or a second configuration framework.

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
| Pit gRPC | Host binding/authentication inputs, lease and frame bounds, supported contract profiles. Account for host-wide driver limit. |
| Bridge Runtime | Context/executor selection, invocation budgets, result policy, ordered Python semantics, managed resource controls, approval snapshot input. Guest semantic policy defined at its actual owner. |
| Bridge Env | `Spec`, provider-specific options, resolution and preparation, child environment/import policy and evidence. Host selects approval policy. |
| Bridge Compiler | Plan/selection/namespace/missing/stub policy, identity and canonical serialization. Pure options, no host scanning. |
| Bridge Observer | Acquisition/process bounds and explicit Build publication inputs; sole owner of observer CLI defaults and asset selection. |
| Bridge composition / channel | Guest launch distribution, explicit endpoint and authentication, channel lease/ingress bounds, trust profile and adapters. Guest validates negotiated contract itself. |

A setting with a host and guest counterpart is not two independently chosen defaults for one negotiated fact. Choose one canonical default for shared policy and have the other side consume explicit resolved input or negotiate its own independently enforced ceiling. Independent Python launch may use its own documented default; Elixir launcher passes resolved values explicitly rather than depending on CLI coincidence. Do not overwrite remote guest policy in a host Context.

## 4. Default and alternative policy

These are normative defaults, not an inventory of implemented option names. Add a selectable option only when that alternate behavior is actually supported and tested.

| Concern | Default | Allowed alternative and guard |
|---|---|---|
| Unresolved incarnation | Verified replacement | Positively verified same-incarnation recovery; clean handoff when proven. No unchecked reconnect mode. |
| Unresolved resource publication | Retire affected session | Future recover/abandon or durable acceptance when implemented. No ledger switch today. |
| Arbitrary user finalizer | No implicit replay | Explicitly retry-safe cleanup type with bounded retry and positive resolution. Not a global retry-any-Python flag. |
| Owned readiness | Mandatory launch-to-peer proof | Equivalent provider/binding proof; never an off switch. |
| Durable records | Current supported version; compatible reader support | Qualified pinned contract or explicit migration, not permissive unknown-record reading. |
| Python results/activity | Faithful managed copied values/refs; serial, reject unsupported managed activity | Strict copy, reference, explicit raw trusted FFI; other qualified activity profiles independently. |
| Pool sharing | Disjoint | Explicit existing sharing opt-in; Endpoint still authoritative. |
| Scope drain | Wait with finite budget | Existing close/invalidate policies, preserving cleanup truth. |
| Environment and security | Explicit interpreter/provider, TLS for remote, no implicit install | Explicit bundled/installed distribution; explicit development loopback exception; approved alternative environments. |
| Build | Strict required selection and namespace validation | Explicit optional omission / unverified stub policy. |

Do not conflate defaults at different APIs. The remediated Pit `Request` owns the shared invocation default of 5,000 ms and maximum of 86,400,000 ms. Bridge Context uses 30,000 ms; distinct product conveniences are legitimate when Bridge forwards the explicit remaining duration rather than resetting it. Existing numeric defaults are source facts, not performance claims. Inventory all remaining scope, queue, active, command, frame, lease, timeout and observation defaults, units and authoritative ceiling relationships. Require positive bounded integers where appropriate; no magic `0`/`nil`/infinity without explicit semantics.

## 5. Lifetimes and secrets

- Startup config is immutable per instance. Construct two runtimes with different names, topology, limits and policy; neither can read the other's settings. A config change creates an explicit replacement/reconfiguration operation with lifecycle effects, not background mutation. Do not promise hot reload. Host desired topology/withdrawal is reapplied before admission on restart; transient drain/exclusion is instance-local. Durable custody records are operational facts, not desired config.
- Context is an immutable per-call policy input with derived fresh invocation span and consumed budget. Approval snapshots are scoped to generation/fence and host policy identity. On policy change that demands revocation, withdraw affected admission and refresh the contexts/approvals; do not allow a stale snapshot to silently authorize a changed fence.
- CLI args and trusted config files are explicit inputs to the same owner validation. Host-wide OTP configuration is reserved for actual dependency-wide settings (e.g. native gRPC driver max message length). Standard Mix/Hex/PATH/HOME/TMPDIR semantics remain separate; child-only environment overrides belong to external processes. No Snake-specific OS selectors or global `Application.get_env` lookups in leaf components. No interpreter fallback, shell activation, or package installation on startup/compile.
- Credential files and explicit secret references are allowed. Keep credential values out of manifests, config inspection, exceptions, Telemetry, OTP crash status and process command lines. Validate presence/permissions at the effect boundary. Do not log raw request/payload or provider command output that contains secrets. Redacted resolved-config introspection is read-only and safe; it may report source/precedence of a value, not sensitive bytes.

## 6. Acceptance

The owner-specific resolver tests cover missing/unknown/duplicate keys, type/units, nil versus absent, defaults versus explicit values, nested replacement, hard bounds, invalid cross-field combinations and redaction. A leaf and the product composition resolve identical options to identical semantic config. Host and Python standalone launch use documented equivalent effective policy, enforce negotiated bounds and fail on unsupported combinations. Test two distinct runtime instances, reconfiguration/restart, Context and Env/Compiler input isolation, and absence of custom env/global reads. Audit all remaining `Keyword.get`, struct defaults, Python CLI defaults and direct entry paths: local derived fallback is acceptable only if it delegates to the owning definition or is demonstrably unrelated to policy.

The remediation plan owns the inventory/refactor and tests; this contract does not require an abstract configuration platform.

## 7. Current resolved-input inventory (selected source anchors; incomplete)

| Setting | Current source location / value | Remaining resolution work |
|---|---|---|
| Pit request duration | `Core.Request`: default 5,000 ms; maximum 86,400,000 ms | Verify budget consumption at every queue, forwarding, admission and RPC boundary. |
| Bridge invocation duration | `Context`: 30,000 ms convenience | Keep distinct from transport readiness and lease; avoid reset on forwarding. |
| Pool reservations / queue | `Pool.Model.new`: max_active defaults to member count; max_queue 128 | Document override, hard bounds, zero queue and direct-vs-observed eligibility semantics. |
| Pit gRPC readiness | `GRPC.Config`: default 5,000 ms; accepted 1–30,000 ms | Distinguish readiness budget from call and cleanup duration. |
| Leased session | Pit gRPC and Bridge guest/channel: default 30,000 ms, range 300–300,000 ms | Current Hello requires exact equality. Consolidate repeated definitions and independent launch configuration; never reset unsafe state from a TTL change. |
| Frame bound | Pit Codec and Python channel: 8,388,608 bytes hard/default; config range 4,096–8,388,608 | Includes protobuf frame and 5-byte gRPC prefix; current host driver is explicitly configured, not silently overridden. |
| Host gRPC driver | `Application.fetch_env(:grpc, :max_message_length)`; effective bound at least frame maximum minus 5, at most 67,108,864 | Genuine dependency-wide config; per-channel semantic ceiling remains independent. |
| Guest RPC ingress | `Guest.profile`: default 32; accepted 2–128 | Reconcile standalone Python CLI and server enforcement with explicit host launch. |
| Guest distribution/trust | `Guest.profile`: bundled and trusted FFI defaults; explicit installed and constrained profiles | Validate external import and security evidence; no implicit interpreter fallback or package installation. |
| Environment | Explicit interpreter or Resolution, child environment overrides | Actual imported dependency/interpreter evidence; policy identity and approval lifetime; forbid import-affecting overrides unless explicitly supported. |
| Compiler/Build | Explicit publication namespace and reserved module inventory | Pure canonical options; do not use ambient host scans or implicit publication selection. |

This is a starting inventory, not an exhaustive canonical resolver. Source-level duplicated Guest defaults and CLI counterparts are still to be consolidated at owning definitions. See [R02/R03](remediation-plan/01-baseline-configuration-contracts.md) for exhaustive inventory and validation work, and [R13](remediation-plan/03-generation-deployment-qualification.md) for environment/approval lifetime. No shared state process is required.
