# Environment, workers and service implementation

**Post-remediation entry conditions.** Env/Guest configuration and isolated launch, capability-aware routing and launch-bound custody now have concrete source mechanisms. Complete R02–R05, R09–R11 and R13/R14 safety/approval/qualification before claiming supported local, owned or remote profiles. E/W/N features below remain feature buildout, not a substitute for those gates. See [implementation status](../implementation-status.md) and the [remediation plan](../remediation-plan/README.md).

These are implementation-phase requirements; the repository guides govern the settled skeleton contracts. Confidence is confidence in including the capability, not a completion score.

## E01 — Complete environment tooling

**98% | Env**. The independent component and explicit Spec, Evidence, Resolution and preparation-plan boundary are selected. Build out actual uv/venv preparation and `:existing` diagnostics; version/ABI constraints, distribution/import names, extras, lock/artifact/container identity, editable-source evidence, installed package versions, hardware and wheel indexes. Resolve absolute local executables; record portable facts with unknowns and provenance. Existing Conda/system environments remain explicit. Implement idempotent preparation as an opt-in command, including offline wheels/caches and air-gapped paths; no compile/startup installs. Keep Env independent of Runtime/Compiler/Pit.

## E02 — Local deployment ergonomics

**97% | Composition and Worker**. Finish practical temporary local workflows: address/identity selection, credentials, environment preparation, authenticated readiness, explicit recovery store, supervision and bounded teardown with returned evidence. Initial owned profile is Linux system-manager Systemd 254+ and unified cgroup v2. Other hosts use externally managed attached guests. An explicit attached subprocess convenience may use best-effort process cleanup but cannot claim Lifecycle.Provider containment. Systemd user-manager or another provider is conditional on equivalent durable identity, bounds and positive reclamation (55% for a second provider now). No automatic downgrade.

## E03 — Setup, status and environment doctor are first-class workflows

**Include | Confidence: 96% | Owner: snakebridge_env and composition tasks**

Installation, environment inspection and live guest readiness answer different questions. Make these explicit developer and operator workflows.

Define explicit, idempotent setup (where supported by the selected environment provider), non-mutating check/doctor, and guest readiness/status commands. Doctor should report interpreter, architecture/ABI, installed distributions, importability of selected modules, guest/channel package compatibility, TLS and provider prerequisites, and relevant device availability; distinguish failed, unsupported, and unknown evidence. Package installation is explicit and opt-in. Support offline/no-network workflows using already-prepared environments and generated code. Tools must redact secrets and provide machine-readable failure reasons alongside human diagnostics. This is developer and operator functionality, not a requirement for runtime code to install or repair itself.

Useful command families include setup, doctor/check, status and verify. They may be exposed as Mix tasks, but the environment provider remains independently callable.

## E04 — Guest distribution buildout

**96% | Bridge composition and Python artifact**. Complete and exercise independent wheel/sdist distribution from the canonical runtime/channel source trees and metadata; keep the sdist self-contained and observer extras absent. Pin declared dependencies, verify generated schema identity against Pit's canonical schema, and provide installation/entrypoint examples for local, remote, container and air-gapped hosts. Public PyPI release is optional (50%), not an architectural requirement. Do not maintain a second authored Python tree.

## E05 — Host-controlled compatibility policies

**97% | Env and composition**. Implement practical exact-lock, reviewed version-range, approved platform/API and deliberately unchecked dynamic policies using observation provenance and independent execution evidence. Approve generation plus worker/incarnation/session fence, then project bounded approvals into Context. Do not freeze observation platform, local paths or mutable operator labels into generated code; permit reviewed cross-platform deployments. Reapprove when evidence or session changes. Core does not evaluate Python package versions. Add clear reports of incompatibility, unknown evidence and explicit unchecked choice.

## W01 — Selection and scheduling policies

**98% | Pool and Endpoint**. Structural-only fenced eligibility observations and final atomic Endpoint admission are selected. Build out policy choices, readiness reporting, queue fairness, priority and bounded reselection diagnostics using the existing neutral requirements; distinguish no suitable workers, temporarily busy, unavailable, queue-full and deadline cases. Do not create admission reservations at a second authority or broadcast per-RPC busy flicker. Reselect only matching proven non-dispatch unscoped invocations within one budget and finite untried set; never reselect scope creation, scoped, completed or unknown work.

## W02 — Liveness and readiness operations

**97% | Binding and Endpoint**. Fenced idle session-loss notifications are the selected mechanism. Port connection backoff, readiness diagnostics, heartbeat/lease visibility and explicit recovery UX. Maintain separate OS containment, session validity, protocol readiness, workload readiness, admission, settlement and cleanup. Never infer cessation or same-incarnation recovery after uncertain work from a healthy connection. No independent health authority.

## W03 — Workload and hardware facts

**94% | Env, host composition and Pool**. Populate neutral eligibility labels, profile, capability and resource facts for CPU, CUDA, ROCm, MPS, device memory, locality, installed libraries and application model requirements. Distinguish declared/negotiated/sampled facts. Sampled utilization is advisory. Selection may rank compatible candidates after hard filtering; no GPU scheduler, device registry or capacity reservation in Core. Hardware/wheel detection remains Bridge tooling. Use explicit requirements and enforce again at Endpoint.

## W04 — Worker warmup and readiness for stateful workloads

**Include | Confidence: 94% | Owner: guest profile and endpoint readiness**

A connected interpreter is not necessarily ready to serve a model or application workload. Initialization, cached model state and cleanup belong to the workload/guest; readiness must reflect their outcome.

Allow an optional workload-owned initialization/warmup hook or explicit operation, bound to one guest incarnation and an environment/profile declaration. Declare whether it is required before admission, its budget, and failure policy. The guest reports readiness only after the required initialization succeeds, or the endpoint records a workload-ready state derived from confirmed completion. Resource teardown belongs to the workload owner under the same lifecycle rules. No model-specific cache, implicit imports or duplicate registration in Snakepit. The first profile may use explicit startup operations rather than a generic hook framework; the design should nevertheless distinguish protocol-ready from workload-ready.

Separate environment preparation from in-process application warmup. Worker replacement invalidates cached state; an initialization failure must not silently advertise usable capacity.

## W05 — Lifecycle management policy

**96% | Composition and custodian**. Build TTL, request-count and memory-triggered recycling, graceful shutdown, explicit replacement, configurable cohorts and policy-driven resizing on endpoint-owned drain. Soft thresholds should drain rather than silently destroy scopes. `:wait`, `:close_scopes`, `:invalidate` are explicit. Pool exclusion preserves existing scoped routes; safe membership removal requires cleanup evidence or an explicit authorized route. Owned replacement requires positive reclamation and valid store authority; attached process replacement remains external. Sampled memory is not proof of reclaim. Autoscaling is optional (45% now), not another pool-owned lifecycle manager.

## W06 — Bounded ingress and workload isolation

**Implement within the selected boundary | Confidence: 95% | Owner: admission edges, pool, endpoint, transport**

A pool queue limit does not bound every caller, BEAM mailbox, RPC thread, payload or guest heap. Admission limits must be expressed at the relevant ownership boundaries.

Define request/frame/resource bounds, concurrent outstanding submissions, queue capacity and wait budget; state who rejects overload, and how that rejection is established before dispatch. Host-level rate limiting or ingress control may be external to Snakepit. No unbounded intermediary tasks, silent dropping, or independent capacity counters. Preserve a single end-to-end remaining deadline; separate connection readiness budgets from request budgets; permit named profiles for workload classes (interactive, long inference, batch). A profile is configuration translated into the same budget/limits, not a new execution route. Optional priority/fairness or per-tenant quotas can be pool policy features if needed; a single shared FIFO does not imply tenant isolation.

## W07 — Pool sharing and membership ergonomics

**89% | Composition/Pool**. Fixed disjoint memberships by default and explicit sharing are selected. Add management operations for restoring selection, changing member lists and operator-visible cleanup routing; distinguish excluding a member from deleting its route. No global fairness promise between independent pools/direct callers, no duplicate capacity authority. Preserve exact scope owner and endpoint fences.

## W08 — Safe failure policy and bounded batch convenience

**Include | Confidence: 91% | Owner: host/pool policy and caller helpers**

Recover circuit breaking, connection backoff, safe retry policy and bounded independent batching without turning ambiguous foreign effects into replayable work.

Offer optional backoff/circuit policy over endpoint availability and application-selected retryable outcomes, preserving the distinction between known rejection and uncertain effect. Reconnection/Hello retry is not invocation retry. A completed exception may have side effects. An unknown outcome is never automatically replayed unless a separate explicitly idempotent application protocol supplies the guarantee. Preserve the original workflow budget and cap attempts. A batch/map helper for independent copied-value calls can use bounded host concurrency and return individual outcomes; it must not smuggle owned scopes across Tasks or create an alternative scheduling engine. A domain that already has a circuit breaker should be able to supply its own policy.

## N01 — Named service trust profiles

**98% | Guest/channel and deployment**. Extend the selected trusted FFI and constrained named-service profiles with useful authorization examples, explicit operator configuration and security diagnostics. Constrained service defaults to copied-value-only exact registered application namespaces; no general reflection or resource control. Explicit handle-capable adapters are a later profile only after operation-specific resource authorization. Do not claim an allowlist or named adapter is a Python sandbox; host privileges, credentials and containment remain external policy.

## N02 — Capabilities and limits

**96% | Core, Binding, Endpoint and Guest**. Populate and document capability/limit facts for supported operation families and profile features; negotiate exact versions, reject unsupported mandatory requirements, and record unknown optional facts. Add compatibility/diagnostic examples for named services and alternate bindings. Host suitability stays local; guest authorization remains independently enforced. Do not put Python-specific version rules in neutral Core.

## N03 — Application adapter and helper development

**93% | Guest and composition**. Build application-specific named operation handlers, initialization and teardown hooks, model caching and helper packages within the selected adapter seam. Preparation validates before semantic effects; Guest owns serial execution, settlement, resource staging and session cleanup. Adapters own only their application state. A standalone Python adapter SDK is optional (65%). Use bounded copied values by default; no duplicate object tables or unrestricted reflection under constrained service.

## Remediation prerequisites

Complete C01, C02, C04, C05, C07–C10 before expanding worker/environment operations. Centralized config defines policy and validated limits; owned readiness requires peer-to-launch proof; compatible upgrades preserve custody. Host desired policy is distinct from volatile drain/exclusion. Default recovery is replacement, with positively verified alternatives through the same owners. No speculative profile switches.
