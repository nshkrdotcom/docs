# 11 — Configuration and deployment lifecycle

[Architecture index](../README.md) · [Configuration standard](../configuration.md) · [Environment and generation](06_configuration_environment_and_generation.md)

## Current source — launch and deployment selection

```mermaid
flowchart TD
    API["Generated module digest"] --> A["Host selects profile and release"]
    Pin["Approved target manifest pin"] --> A
    A --> V["Bridge validates manifest and local / remote binding"]
    V -->|invalid or unsupported| X["Reject before provider acquisition"]
    V -->|valid| P["Explicit custody provider and channel"]
    P -->|Linked| L["Acquire original VM-bound Sub session"]
    P -->|Independent| I["Persist intent then prepare / connect / START once"]
    L --> G["Worker.Guest handshake and verified readiness"]
    I --> G
    G --> C["Pin context and use generated API"]
    C --> S["Stop and verify cleanup separately"]
```

Build artifacts and provider credentials are resolved explicitly. No guest installation, interpreter discovery, automatic pool provisioning or remote placement selection on invocation. Replacing a worker requires fresh verified readiness; current fixed pool membership is pinned to its ready descriptors, so replace that composition with fresh members rather than assuming transparent rolling substitution. See [current source](../current-state.md).

**Extended deployment design.** Sections 1–4 retain the configuration, managed topology and planned rolling update/release qualification goals. Clean retention, arbitrary mixed-version upgrade and broad detached package distribution are not current guarantees.

## 1. Resolve before effects

```mermaid
flowchart TD
    D["Owning schema and defaults"] --> R["Pure resolver"]
    H["Explicit host inputs"] --> R
    O["Documented narrower overrides"] --> R
    R --> V{Types, keys, ranges and combinations valid?}
    V -->|no| Err["Structured invalid configuration"]
    V -->|yes| I["Immutable instance configuration"]
    I --> T["Validate complete topology and store declarations"]
    T --> X["Explicit external resolution and evidence"]
    X --> N["Negotiate effective limits and capability profile"]
    N --> A{Approval and readiness satisfied?}
    A -->|yes| Work["Admit eligible work"]
    A -->|no| Unavailable["Unavailable with redacted reason"]
```

Defaults are applied once. Required choices are explicit. Absence, nil, false and empty collections have distinct meanings. Unknown or duplicate keys are errors; collections are replaced unless their owning definition declares a merge. Narrower options cannot weaken enclosing trust, approval, authority or hard limits. The host uses immutable resolved inputs per instance, not hidden Application environment or a configuration server. Genuine dependency-wide configuration remains host-wide. Foreign child environment overrides are scoped to the intended child and cannot silently shadow guest/observer imports.

## 2. Environment and approval lifetime

```mermaid
flowchart LR
    Spec["Declared Env.Spec"] --> Res["Explicit interpreter and Env.Resolution"]
    Res --> Evidence["Actual import and package evidence"]
    Res --> Obs["Observer acquisition"]
    Obs --> Plan["Pure Plan and generation identity"]
    Evidence --> Policy["Host compatibility policy and identity"]
    Plan --> Policy
    Fence["Current service epoch or worker fence"] --> Policy
    Policy --> Compatibility["Approved deployment and supported pairs"]
    Compatibility --> Grant["Host decision for exact request"]
    Request["Invocation.ref, input, requirements and attempt"] --> Resolve["Resolve approved native dispatch"]
    Resolve --> Grant
    Subject["Attested principal"] --> Grant
    Grant --> Admission["Backend final admission and dispatch correspondence"]
    Deployment["Trusted deployment facts"] --> Admission
    Change["Policy or environment or fence changes"] --> Revoke["Withdraw affected admission"]
    Revoke --> Policy
```

A declaration, installed dependency fact, observation provenance, generated artifact and deployment approval are different data. Operator attestation is labeled as such. Validate intended interpreter and actual imports, including module origin, Python version/ABI and relevant dependency versions; a lock declaration alone is insufficient. The host may approve compatible alternative environments using explicit policy. A deployment approval records compatibility for the current authority. The host grants permission for the actual request at dispatch. Withdrawing eligibility cannot authorize another attempt. Preserve fenced cleanup independently of ordinary revocation.

## 3. Planned member replacement or clean retention

```mermaid
sequenceDiagram
    participant H as Host composition
    participant P as Pool
    participant E as Endpoint A
    participant L as Lifecycle or external operator
    participant B as Healthy Endpoint B
    H->>P: Withdraw A from new selection
    P->>B: Continue eligible work
    H->>E: Drain A with finite policy
    E->>E: Finish admitted work and resolve scopes
    alt Positive clean handoff and compatible contracts
        E->>L: Authorize retained incarnation handoff
    else Replacement required
        E->>L: Retire through valid custody or external owner
        L-->>E: Verified replacement and peer evidence
    end
    E->>E: Negotiate, warmup and verify readiness
    H->>H: Refresh approval for new fence
    H->>P: Restore A to eligible membership
```

Volatile drain and exclusions are instance actions. Host desired withdrawal is reapplied on restart before admission. Existing scope cleanup routes remain attached to their original endpoint until resolved or revoked. Planned retirement withdraws admission before lifecycle action. Compatible releases preserve custody records; unsupported peer or record formats fail closed. Other members may serve throughout; the system does not promise zero downtime or live-handle migration.

## 4. Distribution and qualification pipeline

```mermaid
flowchart TD
    Canon["Canonical source trees and protocol"] --> Pit["Canonical Pit packages"]
    Canon --> Stage["Resolve canonical dependencies"]
    Stage --> Bridge["Canonical Bridge packages"]
    Canon --> Guest["Verified descriptor and Python guest assembly"]
    Pit --> Consumer["Detached public Hex consumer"]
    Bridge --> Consumer
    Guest --> Install["Clean Python wheel or sdist installation"]
    Consumer --> Live["Live authenticated execution and lifecycle checks"]
    Install --> Live
    Live --> Matrix["Qualified profile / artifact compatibility matrix"]
```

The application packages and the guest distribution are independently built and identified. Release publication must satisfy the [canonical Direct/Full ownership boundary](../20261219/direct.md). Build, integrity, origin, reproducibility, native export compatibility, actual import evidence and live runtime qualification are separate checks. A source projection or self-consistent manifest cannot stand in for them. See [conformance](../qualification.md).
