# Snakepit and SnakeBridge architecture

This design separates **where a call goes**, **who may execute it**, and **who may stop the worker**. The first deployment has one Elixir authority and can call Python workers on the same machine or over an authenticated network. Direct invocation is a complete path. A pool is an optional scheduler over independently supervised endpoints.

Extract the three ZIPs beside one another as `snakepit/`, `snakebridge/`, and `architecture/`. The code, repository guides, and this short cross-repository docset form one specification. The code owns types, callbacks, transitions, and executable examples. The guides own lifetime and failure semantics. This README is the architectural overview; it is not an implementation work list.

## Source projects and published products

| Repository | Source project | Reason for its boundary |
|---|---|---|
| Snakepit | `snakepit_core` | Portable values, identities, scopes, outcomes, effect contracts, and pure attempt transitions; no external dependencies or owned processes. |
| | `snakepit_worker` | A usable standalone endpoint, serialization, caller ownership, connection/incarnation state, and owned lifecycle integration. Depends only on Core. |
| | `snakepit_grpc` | Actual transport, authentication, framing, leased sessions, and protocol negotiation. Depends on Core and gRPC libraries, independently of worker scheduling. |
| | `snakepit_pool` | Optional bounded admission and selection over targets. Depends only on Core; it owns no guest or OS process. |
| | `snakepit` | The initial host composition: topology validation, target resolution, and supervision. |
| SnakeBridge | `snakebridge_runtime` | Python lowering, generated/dynamic invocation, and the semantic guest. Source dependency: Core only. |
| | `snakebridge_compiler` | Pure offline observation validation, semantic IR, selection, emission, and verification data. No dependencies. |
| | `snakebridge` | Runtime defaults, Python launch profile, explicit observation and generation tools. |

There are **eight component/composition Mix projects plus two tooling roots**. Two additional Bridge fixture projects bring the actual delivered `mix.exs` count to twelve; they are acceptance consumers, not production components. The roots have no application code. Weld produces **two products**, `snakepit` and `snakebridge`; the latter depends on the former. Internal source projects are not additional Hex releases. Flattening changes package/application ownership of compiled files, not execution authority or supervisor boundaries.

The source graph makes a compiler-only build and a runtime-only caller possible without loading a worker host or gRPC. The initial published products intentionally include their entire internal closures. A thin published caller would require another artifact choice later; this design does not pretend that source separation alone makes a flat package small.

## The common call boundary

```mermaid
flowchart TD
  A["Generated or dynamic Python call"] --> B["Bridge runtime: Python lowering"]
  B --> C["Executor: portable target"]
  C --> D["Standalone endpoint"]
  C --> E["Optional pool"]
  E --> D
  D --> F["Binding: gRPC session"]
  F --> G["Local or remote Python guest"]
```

`Target` carries authority identity, a selector, and optional `node`. It carries no PID, Registry tuple, socket, or local absolute timestamp. The initial executor accepts `node: :local`; another node selector is explicitly unsupported by that executor. **A locally owned Elixir endpoint can still connect to a remote Python guest.** Guest placement lives in the binding configuration, independently of the optional future Elixir-owner selector.

The pure Core defines this boundary but performs no lookup or I/O. An executor is separately injected into a Bridge context. Every crossing carries a remaining duration and a trace. Trace, request, attempt, and guest-incarnation identities have distinct purposes; tracing is neither authorization nor an idempotency guarantee.

## Ownership and recovery

An endpoint owns one guest session, one serial execution gate, its current attempt, and its scopes. A pool owns only its queue and local reservations. Scope descriptors already carry their endpoint identity, so a pool derives affinity from that data. A pool restart loses its pending work; it does not discard healthy endpoint scopes or pretend the guest stopped.

For an owned worker, the lifecycle custodian and endpoint form one restart unit. The custodian's durable provider record survives that unit. Recovery must reconcile an earlier launch and prove its workload reclaimed before replacement. An attached endpoint has no OS termination authority: it can close its session, quarantine, and require authenticated recovery evidence. The network guest enforces its own serialization and expiring session authority; an Elixir process cannot serialize unrelated external clients merely by serializing itself.

An invocation settles as `rejected` when non-dispatch is established, `completed` on a matching terminal result or guest exception, or `unknown` when execution may have occurred. **Outcome, eligibility for another call, and reclamation are three different facts.** No layer retries an uncertain Python operation automatically. Reconnect does not revive handles.

## Bridge's functional core

The offline compiler is Bridge's dependency-free functional core. Python lowering is also pure and stays beside the runtime API that consumes it. A second shared-contract package would duplicate Core's identity, placement, and ownership vocabulary without creating an independent consumer. Runtime invokes the injected executor; compiler emission merely names that runtime API and does not load it. Ordinary `mix compile` neither observes Python nor installs an environment nor publishes generated files.

## Review and evidence

Start with [decisions.md](decisions.md), then the focused guides in each repository. [requirements.md](requirements.md) reconciles the literature and the three correction documents. [validation.md](validation.md) distinguishes executable specifications, observed checks, and gates that could not run in this workspace. Native compilation, real gRPC invocation, Weld qualification, and a detached consumer must not be inferred from Python unit tests or static checks.

The decisive correction is to the call and ownership boundaries, not the directory count. Sources: `0200_architecture_requirements.md`; `0210_distributed_architecture_reset.md`; `0220_mix_composition_and_rebuild_spec.md`; `snake20261127.zip::snakepit_bridge_slop_report/0006_why_decompose.md`; `snake20261128.zip::snake/historical_designs/03_snakepit_decomposition/snakepit_rearch/03_pool_layer.md`.
