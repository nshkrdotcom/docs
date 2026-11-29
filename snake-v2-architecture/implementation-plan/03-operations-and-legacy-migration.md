# Operations, developer experience and feature recovery

**Post-remediation entry conditions.** The current source retains Endpoint publication state, guest unsafe-incarnation evidence and versioned custody records. Complete source and native fault obligations under R09–R11/R15 before exposing operational recovery, replacement or upgrade as supported. The feature recovery ledger below remains the destination map, not a current implementation checklist. See [implementation status](../implementation-status.md) and the [remediation plan](../remediation-plan/README.md).

Recover the useful capabilities of the working legacy systems as requirements, not their duplicated state or accidental implementation coupling. Port isolated algorithms, functions, Python helpers and test cases where their semantics fit the designated owner. Redesign code that conflicts with endpoint admission, resource ownership, one compiler plan or uncertain outcomes. The architecture is greenfield: no legacy wire protocol, compatibility alias family, implicit installer or migration facade is required.

## Operational requirements

Operational events and diagnostic snapshots flow outward from their authoritative component. A telemetry collector, logger or metrics store cannot decide whether a guest is safe to reuse.

```text
Endpoint / Pool / Binding / Custodian / Guest / Observer
                          |
                bounded derived observations
                 /          |           \
               logs      status        spans/metrics
                             |
                       operator tooling

     Management commands return to the designated authority;
     observability data never substitutes for admission or custody.
```

## O01 — Derived telemetry, diagnostics and a usable status surface

**Include | Confidence: 97% | Owner: authoritative effect components and host-selected instrumentation**

Expose useful derived worker/pool statistics, status, telemetry, logs and causal traces while keeping observations separate from execution and custody authority.

Define events/snapshots for queue/admission, rejected/completed/unknown outcomes, dispatch and guest duration where measured, endpoint readiness and incarnation changes, session loss, scope/resource counts and cleanup, custodian recovery/retirement, and build/observation coverage. Identify the owner of each observation and carry trace/request/attempt identity where appropriate. `status` should distinguish configured, starting, ready, busy, draining, unavailable, quarantined and unresolved custody, with bounded reasons. Pool statistics are logical queue/reservation counts, not claims of physical worker capacity. Python events/logs may be forwarded through a bounded optional channel or host logging integration; include source identity and severity, control backpressure, redact tokens/args/data and bound metadata cardinality. Telemetry exporters and UI are optional consumers; losing them must not alter execution truth. Inject synchronous observation sinks in effect leaves, declare Telemetry directly in Pit composition and wire ordinary :telemetry.execute/3; no lossy intermediary reporter or external dependency in Core/Worker/Pool. Handlers must be fast and not decide admission.

## O02 — Causal spans, workflow contexts and timeout profiles

**Include | Confidence: 93% | Owner: Core trace contract and Bridge/host convenience layer**

A multi-step workflow may share one deadline and trace tree instead of starting a new full timeout and unrelated span for each call.

Specify trace root, child span creation and parent relation across logical call, pool queue, dispatch, guest execution and cleanup; distinguish retry attempts and request identity from trace correlation. Propagate remaining duration budgets, not remote monotonic timestamps. A host workflow/context helper can derive reduced budgets and child traces from its own monotonic clock; explicit runtime options remain distinct from Python kwargs, and copied defaults are not scope-owner delegation. Named timeout/workload profiles are configuration of the existing contract. Metrics can correlate queue and execution durations without subtracting timestamps from different clocks. Sampling/redaction/export are host policy. Tracing grants no authority or deduplication semantics.

## O03 — Recovery-store authority and operator recovery workflow

**Include | Confidence: 90% | Owner: owned lifecycle provider and host composition**

Expose read-only recovery inventory, explicit authorized reconciliation/reclamation and actionable reports of unresolved containment identity, permissions and state. Operators must not need to edit a ledger by hand or blindly kill Python processes. Records retire only on positive evidence. Deployment-enforced lifetime store exclusivity prevents concurrent owners; store-namespaced containment identities prevent accidental cross-store collisions. Loss of authority withdraws admission and quarantines locally; never reclaim without current authority. Stronger claim providers are optional, not assumed native BEAM locks. Durable obligations survive removal from desired topology.

## O04 — Composition and lifecycle helpers for scripts and application tests

**Include | Confidence: 90% | Owner: public composition convenience layer**

Provide script runners, temporary topologies, readiness helpers and ExUnit fixtures using the same owned/attached configuration and invocation contracts. Wait for declared readiness, provide a Context, and return cleanup evidence. Do not install packages implicitly, start unrelated OTP applications, halt the VM or treat attached workers as owned. These are optional consumer tools, not new runtime processes.

## Features to recover by destination

| Destination | Functional inventory |
|---|---|
| Worker | Initialization hooks, warmup, persistent model state, readiness, TTL, request-count and memory-based recycling, graceful drain/shutdown |
| Pool | Named pools, per-pool settings, affinity, selection strategies, bounded queues, backpressure, batching, circuit breakers, safe retry/backoff |
| gRPC | Heartbeat/lease monitoring, connection diagnostics, Python logging/telemetry forwarding, negotiated sessions |
| Pit composition | Worker/pool statistics, status, operator recovery/reclamation, explicit topology and script/test lifecycle helpers |
| Env | Interpreter discovery, virtualenv/provider integration, dependency and package-version evidence, hardware/wheel selection, setup/doctor/check |
| Observer | Runtime introspection, native signatures, stub acquisition, documentation extraction, bounded public API discovery, explicit build orchestration |
| Compiler | Public-surface selection, coverage reports, idiomatic function/class wrappers, constructor/method names, overloads, typespecs, converted docstrings, generation identity |
| Runtime and guest | Native descriptors, copied value extensions, resource scopes, context managers, structured Python exceptions, explicit object operations, iterators, application helper modules |

## Capability disposition ledger

The following ledger records where the useful feature surface belongs. `F` items are retained as explicit extension prerequisites rather than first-profile implementation requirements.

| Capability area | Design disposition / recommendation |
|---|---|
| Direct command execution and Python FFI | Neutral invocation + Bridge dynamic/generated ABI; N03 custom operations. |
| Several named pools and independent settings | Composition; W01/W03/W06/W07 policy provisions. |
| Session affinity and Python objects | Exact scoped handles/endpoint ownership; P05/P06 lexical and explicit reference policy. |
| Python adapters, model caching, init/cleanup | N03 custom guest seam; W04 workload readiness. |
| Custom Python helper packs, discovery and generated helper functions | P10 declared helper artifacts and normal ABI; N01 constrained service policy. |
| Pool readiness, stats and status | W01/W02, O01, O04. |
| Worker TTL, request-count/memory recycling, cleanup | W05, O03; positive owned containment proof retained. |
| Heartbeat and health monitoring | W02, O01; no separate health authority. |
| Circuit breaker, backoff, timeout and bounded batch | W06, W08, O02; no uncertain replay. |
| Process/thread worker profiles | Process isolation/serial profile retained; F03 concurrent profile conditional. |
| Python setup, package versions, wheel choice and hardware detection | E01/E03/E05, W03; provider/tool layer, not neutral Core. |
| Script startup, temporary runtime and test helpers | E02, O04. |
| Remote/externally managed workers | Core architecture; E04, N01/N02/N03 operational/semantic provisions. |
| Python bytes/complex/temporal/container types | Bounded neutral values plus P04 extensions. |
| Graceful serialization and auto-ref | Staged mixed results; P05 explicit copy/reference policy; no heuristic silent eviction. |
| Generators and Enumerable conveniences | Pull cursors; P03 explicit termination and optional wrapper. |
| Push streams/progress and callbacks | F01/F02 deferred until profile guarantees are established. |
| Context managers and scoped resource helpers | P06/P07; no independent session manager. |
| Python object representation/length/item/mutation | Dynamic operations plus P09 explicit protocol helpers; no hidden remote Inspect. |
| Structured Python/ML errors and bang variants | P08, preserving Outcome. |
| Async adapter/coroutine behavior | P02 activity policy; F03 separate concurrency. |
| Signature tiers, native APIs, stubs, overloads | P01, G01/G02. |
| `python_deps`, used/all/docs modes, script scanning | G03 explicit declaration/discovery/selection; no hidden compile-time scanning. |
| Generated function/class helpers, names, typespecs/docs | G04/G05; faithful base ABI retained. |
| Docs manifests, discovery, signature/coverage reports | G03/G05; no runtime registry required. |
| Strict/offline generation, regeneration, manifests/locks | Immutable selected generations plus G06/G08 identity contract. |
| Python/Elixir telemetry, logging, correlation and GPU metrics | O01/O02 and W03; optional derived exporters. |
| Zero-copy/large ML arrays and embedded runtime alternatives | F04/F05 explicit future profiles; no false locality or lifetime guarantee. |
| Durable jobs, distributed control plane and automatic failover | F06; later independent contract, not synchronous call retries. |
| Compatibility facades, implicit installers, duplicated registries/serializers, old compiler hooks | Rejected mechanisms; their useful user-facing motivations are addressed by the corresponding features above. |

## Additional or substantially redesigned mechanisms

| Mechanism | Required contract |
|---|---|
| Shared Python environment and compatible guest selection | E01/E05: declaration, portable evidence, host-controlled compatibility and local resolution |
| Eligibility observations and capability-aware workloads | W01–W03: bounded derived observations, final endpoint admission |
| Named-operation trust profiles | N01–N03: authorization, negotiated capabilities, guest adapter contract |
| Explicit Python activity and result semantics | P02/P03/P05: awaitables, consumed-item failure, materialization and ownership |
| Versioned ABI and symbol availability | G01/G06/G08: availability, plan/compiler identity, manifest and compatibility |
| Independent guest distribution | E04: deployable guest with version/schema/dependency identity |
| Binary data-plane semantics | F05: bounded bulk copy, separate future zero-copy and locality/lifetime contract |

Porting a feature is not permission to restore duplicated registries, independent pool/session authorities, global process-kill sweeps, arbitrary unsafe codecs or compile-time implicit installs. In particular, retain error translation as presentation over Outcome, retry policy as bounded selection only with safe evidence, and telemetry as derived state.


## Porting starting points in the source trees

The following are concrete implementation areas from the working codebases that may supply reusable algorithms, tests and helpers. The requirements above govern their new behavior; these are not instructions to copy whole subsystems. No historical design document is needed.

| Feature family | Snakepit legacy implementation areas | SnakeBridge legacy implementation areas |
|---|---|---|
| Environment and diagnostics | `lib/snakepit/python_runtime.ex`, `python_packages.ex`, `python_version.ex`, `env_doctor.ex` | `lib/snakebridge/python_env.ex`, `env.ex`, `wheel_selector.ex` |
| Scheduling and safe policies | `lib/snakepit/pool/`, `retry_policy.ex`, `circuit_breaker.ex`, `executor.ex` | Runtime timeout/profile convenience, not a second scheduler |
| Adapter and helper behavior | `priv/python/snakepit_bridge/base_adapter.py` | `lib/snakebridge/helpers.ex`, `helper_generator.ex` |
| Values, errors and resources | Adapter/worker isolation and cleanup examples | `priv/python/snakebridge_types.py`, `lib/snakebridge/types/`, `error_translator.ex`, `with_context.ex`, `stream_ref.ex` |
| Generation and documentation | — | `lib/snakebridge/generator/`, `docs/`, `coverage_report.ex`, `scanner.ex` |
| Operations | `lib/snakepit/telemetry/`, `telemetry_metrics.ex`, `runtime_cleanup.ex` | `lib/snakebridge/telemetry/`, `test_case.ex`, `runtime_context.ex` |

Use actual code behavior and semantic test cases as migration inputs, not the old registries, lifecycle bookkeeping or mutable generation state.

## Remediation prerequisites

Complete C04, C05, C07, C09–C12 before broad operations tooling. Versioned durable records retain original custody identity across compatible updates; positive proof alone permits retirement. Operator commands distinguish volatile admission actions from durable desired topology. Qualify real Systemd, native supervision and independent artifacts; keep proof and unknowns visible, not masked by a retry or successful subsequent start.
