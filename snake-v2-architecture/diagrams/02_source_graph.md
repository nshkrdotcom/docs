# 02 — Source graph and package ownership

[Foundation D-45](../foundation-freeze.md) fixes package identities. Arrows show dependencies. The graph highlights common edges. Each reusable Mix library owns its same-named OTP application.

```mermaid
flowchart TD
  snakepit_worker --> snakepit_core
  snakepit_managed --> snakepit_core
  snakepit_managed --> snakepit_worker
  snakepit_pool --> snakepit_core
  snakepit_grpc --> snakepit_core
  snakepit_sub --> snakepit_core
  snakepit_sub --> snakepit_worker
  snakepit_sub --> sub
  snakepit_direct --> snakepit_core
  snakepit_direct --> snakepit_worker
  snakepit_direct --> snakepit_sub
  snakepit --> snakepit_core
  snakepit --> snakepit_worker
  snakepit --> snakepit_managed
  snakepit --> snakepit_pool
  snakepit --> snakepit_grpc
  snakepit --> snakepit_sub
  snakepit --> snakepit_direct
  snakepit --> sub_ind
  snakepit_jobs --> snakepit_core
  snakebridge_runtime --> snakepit_core
  snakebridge_observer --> snakebridge_env
  snakebridge_observer --> snakebridge_compiler
  snakebridge_direct --> snakebridge_runtime
  snakebridge_direct --> snakebridge_env
  snakebridge_direct --> snakepit_core
  snakebridge_direct --> snakepit_direct
  snakebridge --> snakebridge_direct
  snakebridge --> snakebridge_runtime
  snakebridge --> snakepit_core
  snakebridge --> snakepit
```

## Choose a dependency

| Consumer | Package | What it owns |
|---|---|---|
| Generated client with a borrowed executor | `snakebridge_runtime` | Context, semantic invocation, value conversion and outcomes. Its only product dependency is `snakepit_core`. |
| Pinned external Python or Rust | `snakebridge_direct` | Launch preparation and a ready client over `snakepit_direct`. |
| Managed application | `snakebridge` | Composition with the full `snakepit` runtime, using the same generated API. |
| Reproducible build from evidence | `snakebridge_compiler` | Pure transformation to typed exports, manifests, modules and vectors. |
| Environment preparation | `snakebridge_env` | Explicit resolution of deployment intent to approved local artifacts. |
| Live inspection and generation | `snakebridge_observer` | Effectful acquisition, interpreter and Cargo queries, compiler invocation and atomic output. |

The graph describes Mix edges. Only the chosen deployment starts runtime owners. Installing the full product does not enable every service. The graph treats third-party process packages as external dependencies and leaves their internal graph to their own manifests.

## Snakepit composition

| Package | Responsibility |
|---|---|
| `snakepit_core` | Pure values, requests, authority contracts, admission and settlement rules, codecs and executor behavior. |
| `snakepit_worker` | The execution endpoint, guest binding and process-provider interface. |
| `snakepit_sub` | Adapts the external process provider to Worker. Independent operation requires the optional provider package. |
| `snakepit_direct` | Constructs a pinned endpoint. Recoverable ownership adds the managed extension explicitly. |
| `snakepit_managed` | Durable launch intent, cold-start reconciliation and provider recovery. |
| `snakepit_pool` | Bounded selection over arbitrary Core executors. |
| `snakepit_grpc` | Protobuf projections and gRPC carriers for authority and guest traffic. |
| `snakepit` | Managed topology, registration, routing and authority service. |
| `snakepit_jobs` | Optional durable job store and runner contract. |

Each extension has an explicit host configuration. A missing capability fails construction. A scheduler can consume Core without Worker. A custom executor can implement the same contract without importing a language SDK.

## Optional edges

`snakepit_sub` can select `sub_ind`. `snakepit_direct` can use `snakepit_managed` for recovery. `snakebridge_direct` can opt into `pythonx`. The host supplies `snakepit_grpc` for a Direct gRPC deployment or `snakepit_jobs` for durable work with Full. Compiler and Observer stay outside both runtime products. Protobuf sources belong to the Pit gRPC extension. Pit owns the neutral guest SDKs and Bridge owns the language handlers.

Resolve source paths during development and package versions for a detached candidate. Require a consumer selecting both root pairs to load one copy of each shared module and asset. Verify the minimal consumer separately so a Full dependency cannot mask an accidental import.

Next · [Diagram index](README.md)
