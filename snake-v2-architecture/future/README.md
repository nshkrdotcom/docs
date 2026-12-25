# Future capabilities

> **Design status:** future or separately qualified capabilities. The [current source baseline](../current-state.md) distinguishes actual implementation from these proposals. Do not treat examples or API shapes below as currently shipped interfaces.


The [source consumer](../initial-build.md) is the development baseline. Remote native custody keeps the execution authority on the controller. Routing to another execution authority, durable scheduling and live service adoption have distinct requirements.

[System architecture](../README.md) · [System requirements](../requirements.md)

The execution, ownership, lifecycle, wire, semantic and generation contracts in the architecture define the initial design. This section specifies functional expansion beyond that design. A capability description does not announce implementation or availability. Each extension uses the existing component boundaries and preserves the required safety properties; a distinct execution profile is needed wherever its guarantees differ from the serial managed profile.

| Document | Functional scope |
| --- | --- |
| [Environment, workers and services](01-environment-workers-and-services.md) | E01–E05, W01–W08, N01–N03: environment preparation, richer deployment and scheduling, workload isolation, custom services |
| [Python semantics and generation](02-python-semantics-and-generation.md) | P01–P10, G01–G08: richer Python operation/value coverage, resource conveniences, observation and generation |
| [Operations](03-operations.md) | O01–O04: status, diagnostics, workflow budgets, operator and developer tools |
| [Additional execution profiles](04-conditional-extension-profiles.md) | F01–F06: streaming, callbacks, concurrent and embedded execution, data planes, distributed durable work |
| [Distributed execution](05-distributed-execution.md) | F06: multi-BEAM authority placement, routing, ownership, admission and failure semantics |

Core declares portable data, pure validation and the execution ports. Worker owns admission and local scope routes; Pool owns selection state; bindings own transport; guest owns foreign resources; Env owns interpreter resolution; Observer owns acquisition and Build; Compiler owns pure planning. Host applications select policies and integrations. Extensions must not create competing owners for these facts.

Configuration uses the [configuration standard](../configuration.md). Unsupported profiles are not exposed as working configuration modes. Support for an extension requires explicit limits, authorization, ownership, failure and cleanup semantics, and the applicable [conformance cases](../qualification.md).

## Multilingual ecosystem expansion

The [ecosystem vision and roadmap](../vision.md) governs the rationale for additional language frontends, representative Rust library families, reusable mappings, contributed integration recipes and scale evidence. These are proposed extensions through existing component boundaries, not an implicit runtime registry, new universal language ABI or expansion of the initial supported tuple. Refer to [X qualification](../qualification.md#x--ecosystem-scale-and-integration-economics) before claiming broad coverage.
