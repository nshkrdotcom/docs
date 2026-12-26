# Architecture diagram atlas

**Reading convention:** the Current source panels follow the [published integration revisions](../current-state.md) after Round 010. Extended design sections preserve the broader architecture, including attached/gRPC, Systemd as an alternative provider, managed scheduling, jobs and distributed authority. They are not claims of implemented or qualified behavior. The [package graph](02_source_graph.md) records source dependencies; each repository root `mix.exs` is the authority for active QC scope. Future gRPC and Jobs projects are shown separately, not active runtime dependencies.


Use the [current stdio path](../initial-build.md#choose-custody) to interpret these development diagrams. The linked stdio baseline has one `Worker.Guest` and one Sub session per client, plus one Port above the started-app baseline. Only Independent custody needs persistent intent and takeover.

[System architecture](../README.md) · [Architecture contracts](../decisions.md) · [Interfaces](../interfaces.md) · [Configuration](../configuration.md)

The diagrams specify the structural, behavioral and deployment models of Snakepit and SnakeBridge. Together they describe the component architecture, neutral execution ports, OTP authority, foreign semantics, wire protocol, custody and generated artifacts. Future execution profiles are defined in [future capabilities](../future/README.md).

The [ecosystem vision](../vision.md) adds the ecosystem-level view in [01](01_system_overview.md) and the integration-reuse feedback in [06](06_configuration_environment_and_generation.md). Existing diagrams remain the detailed technical views for their selected profiles.

For the [runnable integrations](../initial-build.md#run-the-generated-examples), follow the [client and host choices](02_source_graph.md#example-dependencies), [generation](06_configuration_environment_and_generation.md) and [guest dispatch](07_guest_semantics_and_trust.md).

## Diagram index

| Chapter | Coverage |
| --- | --- |
| [01 — System overview](01_system_overview.md) | System context, functional layers, deployment, independent configuration dimensions and extension boundaries. |
| [02 — Source graph and package ownership](02_source_graph.md) | Direct and Full source compositions, dependency direction, canonical packages, canonical shared ownership, tooling and guest assets. |
| [03 — Execution paths](03_execution_paths.md) | Direct, pooled and scoped invocation; eligibility, final admission, resource affinity and drain. |
| [04 — Runtime ownership and supervision](04_runtime_ownership_and_supervision.md) | OTP composition, logical references, failure domains, recovery stores and process-state ownership. |
| [05 — Distribution and failure boundaries](05_distribution_and_failure_boundaries.md) | Portable identity versus placement, execution outcomes, binding loss, compatibility and distributed authority boundary. |
| [06 — Configuration, environments and generation](06_configuration_environment_and_generation.md) | Explicit policy resolution, environment evidence, deployment approval, compiler Plan and independent guest distribution. |
| [07 — Guest semantics and trust](07_guest_semantics_and_trust.md) | Guest operation transaction, trust profiles, result policies, Python values, managed activity, cursors and cleanup. |
| [08 — Resource publication and incarnation recovery](08_publication_and_recovery.md) | Physical settlement versus delivery, original-owner publication, session fencing, recovery and cleanup obligations. |
| [09 — Owned containment and durable custody](09_owned_custody.md) | Current Sub Linked and Independent custody; retained alternative Systemd provider design and generic owned/attached contracts. |
| [10 — Wire protocol and compatibility](10_wire_and_compatibility.md) | Current serial PG2 framing, distinct future attached gRPC protocol, retained PA1 authority design and compatibility identities. |
| [11 — Configuration and deployment lifecycle](11_configuration_and_deployment.md) | Resolve-before-effects, policy and approval lifetime, planned member replacement and distribution qualification. |
| [12 — Snakepit functional core and effect boundaries](12_functional_core.md) | Actual Guest shell/reducer and bounded Inbox; generic ports and future distributed placement. |

## How the views fit together

```mermaid
flowchart TD
    A["01 System overview"] --> S["02 Source and artifact graph"]
    A --> C["12 Functional core and ports"]
    C --> E["03 Execution paths"]
    E --> O["04 Runtime ownership"]
    E --> W["10 Wire protocol"]
    O --> F["05 Failure and placement boundaries"]
    W --> G["07 Guest semantics and trust"]
    F --> R["08 Publication and recovery"]
    G --> R
    O --> K["09 Owned custody"]
    R --> K
    S --> B["06 Environments and generation"]
    B --> D["11 Deployment lifecycle"]
    K --> D
    C -. future placement .-> X["Distributed execution profile"]
    F -. future authority .-> X
```

The dependency graph describes source imports and component boundaries. Execution diagrams describe calls and information flow, not source dependencies. Supervision diagrams describe process ownership and restart boundaries, not the location of the foreign guest. Sequence diagrams express required ordering and correlation; they do not imply one process per arrow or object. State diagrams describe the authority responsible for each transition, not a new global state machine.

## Cross-cutting contracts

| Design question | Read together |
| --- | --- |
| What can execute, and who admits it? | [03](03_execution_paths.md), [04](04_runtime_ownership_and_supervision.md), [12](12_functional_core.md) |
| What can be established after a failed or lost call? | [05](05_distribution_and_failure_boundaries.md), [08](08_publication_and_recovery.md), [10](10_wire_and_compatibility.md) |
| Who owns a foreign resource and its cleanup? | [07](07_guest_semantics_and_trust.md), [08](08_publication_and_recovery.md) |
| What distinguishes an owned launch from attachment? | [04](04_runtime_ownership_and_supervision.md), [09](09_owned_custody.md) |
| Which identities must remain stable across deployment? | [02](02_source_graph.md), [06](06_configuration_environment_and_generation.md), [09](09_owned_custody.md), [10](10_wire_and_compatibility.md), [11](11_configuration_and_deployment.md) |
| How does the functional core extend to distributed execution? | [05](05_distribution_and_failure_boundaries.md), [12](12_functional_core.md), [distributed execution](../future/05-distributed-execution.md) |

The initial profile places execution authority on one BEAM node, while guests may be local or networked. The future distributed profile extends the effectful placement and authority layer; the neutral data, settlement and ownership contracts retain their meaning. Future profile diagrams do not imply availability of those capabilities in the initial design.

For exact interface identities and signatures, use [Interfaces](../interfaces.md). For cross-boundary invariants, use [Architecture contracts](../decisions.md) and [Lifetime, recovery and compatibility](../evolution-contracts.md). For supported-profile conformance, use [Qualification](../qualification.md).
