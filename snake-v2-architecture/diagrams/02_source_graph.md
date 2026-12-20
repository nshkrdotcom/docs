# 02 — Source graph and package ownership

[Foundation D-45](../foundation-freeze.md) fixes package identities. Arrows show dependencies. The graph highlights common edges. Each reusable Mix library owns its same-named OTP application.

```mermaid
flowchart TD
  BL[snakebridge_lite] --> BR[snakebridge_runtime]
  BL --> PL[snakepit_lite]
  BR --> C[snakepit_core]
  PL --> C
  BF[snakebridge] --> BR
  BF --> PF[snakepit]
  BF --> O[snakebridge_observer]
  O --> E[snakebridge_env]
  O --> BC[snakebridge_compiler]
  BF --> A[snakebridge_channel]
  PF --> W[snakepit_worker]
  PF --> P[snakepit_pool]
  PF --> M[snakepit_managed]
  PF --> G[snakepit_grpc]
  M --> W
  W --> C
  G --> C
  P --> C
  S[snakepit_sub] --> W
  H[Managed Lite host] --> S
  H --> BL
```

Use one canonical owner for the semantic Python guest in Runtime, the Python transport in Channel, build observation tools in Observer and the protobuf sources in Pit gRPC. Load private assets from their owning applications. The Rust guest SDK is a Cargo artifact. Generated clients require neither Full root. Mix workspace tooling and consumer projects remain private.

Resolve source paths during development and package versions for a detached candidate. Require a consumer selecting both root pairs to load one copy of each shared module and asset. Verify the minimal consumer separately so a Full dependency cannot mask an accidental import.

Next · [Diagram index](README.md)
