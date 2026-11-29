# Snakepit and SnakeBridge — Architecture

**Greenfield architecture RFC · Elixir/OTP · foreign execution and semantic interoperability**

Snakepit and SnakeBridge separate **execution** from **language meaning**. Snakepit defines a language- and transport-neutral execution contract, manages worker endpoints and their resources, and optionally schedules calls through pools. SnakeBridge interprets foreign-language semantics, generates Elixir bindings, and lowers calls into that contract. Python and gRPC are the first integrations; neither defines the architecture.

The initial deployment is **one BEAM node**: a host application composes the two welded Hex products and can use local Python workers, remote Python workers, or workers operated by someone else. A monolithic Elixir deployment is *not* a local-only worker deployment. Distributing Elixir-side authorities across multiple BEAM nodes is a separate, later decision.

## Architectural tour

The diagrams are the fastest way to review the design. Each document pairs a GitHub-rendered diagram with the corresponding contracts, tradeoffs, and failure semantics.

| Read | Explains |
| --- | --- |
| **[1. System overview](diagrams/01_system_overview.md)** | The logical architecture; what is inside the first BEAM composition and what can run elsewhere. |
| **[2. Mix boundaries and Weld](diagrams/02_source_graph_and_weld.md)** | Why the eight Mix projects exist; their dependency graph; how they become two published products. |
| **[3. Execution paths](diagrams/03_execution_paths.md)** | The same binding reaching a direct worker, a pool-selected worker, or a remotely hosted worker. |
| **[4. OTP ownership and supervision](diagrams/04_runtime_ownership_and_supervision.md)** | The initial supervision tree; endpoint, pool, and custodian state; owned versus attached workers. |
| **[5. Distribution and failures](diagrams/05_distribution_and_failure_boundaries.md)** | Authority and trace identities, unknown outcomes, resource fencing, and the future multi-node boundary. |

The supporting design records are **[Decisions](decisions.md)** (the tradeoffs), **[Requirements](requirements.md)** (the reconciled requirements), and **[Validation](validation.md)** (what the design and skeletons actually demonstrate).

## The system in one view

```mermaid
flowchart LR
    Call["Elixir caller"] --> Bind["SnakeBridge<br/>binding / lowering"]
    Bind --> Contract["Snakepit.Core<br/>request + target + trace"]
    Contract -->|direct| Endpoint["Worker endpoint"]
    Contract -->|pooled| Pool["Optional pool<br/>admission + selection"]
    Pool --> Endpoint
    Endpoint --> Transport["Communication binding<br/>gRPC first"]
    Transport --> Guest["Guest runtime<br/>local or remote Python"]
    Operator["Worker operator<br/>host or external"] -. "owns lifecycle" .-> Guest
```

This is a **call and responsibility map**, not a dependency or supervision graph. Those are deliberately shown separately in the diagram guides. Selection does not confer process ownership: the same endpoint can be invoked directly or selected by a pool, and the operator controlling the guest may be external to the Elixir application.

## Source composition and publication

| Repository | Mix project | Boundary it establishes |
| --- | --- | --- |
| [Snakepit](https://github.com/nshkrdotcom/snakepit) | `snakepit_core` | Pure portable requests, targets, identity, traces, outcomes, resource contracts, and attempt transitions. |
| | `snakepit_worker` | Independently usable endpoint, per-incarnation execution state, scopes, connection and lifecycle interaction. |
| | `snakepit_grpc` | Network transport, authenticated sessions, negotiation, framing, and wire mapping. |
| | `snakepit_pool` | Optional queueing, bounded admission, selection and scope affinity; no guest lifecycle authority. |
| | `snakepit` | Initial topology validation, target resolution and OTP composition. |
| [SnakeBridge](https://github.com/nshkrdotcom/snakebridge) | `snakebridge_runtime` | Language-aware lowering, public invocation entry points and Python guest semantics. |
| | `snakebridge_compiler` | Dependency-free offline observation, semantic IR, planning, emission and verification. |
| | `snakebridge` | Python integration profile, explicit development tools and product composition. |

The repository roots contain build tooling, not additional product applications. **The Weld publication design has two Hex products, `snakepit` and `snakebridge`**; the latter depends on the former. A Mix boundary is a source/dependency boundary, not automatically a process, deployment unit, or third Hex package. [The composition guide](diagrams/02_source_graph_and_weld.md) shows both graphs and the tradeoffs of this split.

## Execution, authority and failure guarantees

A **direct target** names one endpoint and needs no pool. A **pool target** chooses among endpoints and owns only admission, queueing, reservations and selection. Endpoints own their connection and guest-incarnation state, execution gate and scope routing. A pool restart cannot, by itself, establish that its underlying workers or their objects disappeared.

An **owned worker** is launched and reclaimed through the host's lifecycle authority, with durable recovery obligations. An **attached worker** is operated externally: Snakepit may disconnect or quarantine its endpoint but cannot assume permission to kill the process. The same invocation contract supports both arrangements; their lifecycle guarantees differ.

An attempt is **rejected** when non-dispatch is established, **completed** on a matching terminal guest result, or **unknown** when execution may have occurred but its result cannot be established. Unknown is a caller outcome, not proof that a worker stopped. Eligibility for a subsequent call and physical reclamation require their own evidence. No uncertain effectful call is retried automatically; a reconnect never silently restores the validity of a stale resource handle.

Resource handles identify the owning authority, worker incarnation and scope. Trace, request, attempt and incarnation IDs have distinct roles: a trace links activity across components and machines; it is neither a permission token nor an idempotency key. Limits and deadlines are part of the common contract, not gRPC- or Python-specific accidents.

## Initial monolith; future distribution

**Now:** one local BEAM authority composes endpoints and independent pools; a guest may be on the same host or reachable over an authenticated network. The portable target's optional `node` defaults to `:local` in this composition. This field describes the **Elixir-side authority location**, not the guest's IP address. Nonlocal Elixir authorities are not silently implemented by setting it.

**Later:** selection, endpoint management, or other authorities may be placed on additional BEAM nodes. The contract already distinguishes authority placement, worker identity, execution attempts, scope ownership and trace propagation. Membership, remote invocation, fencing and consensus are deliberately not presumed solved; any distributed composition must preserve the existing ownership and outcome guarantees. See [Distribution and failures](diagrams/05_distribution_and_failure_boundaries.md).

## What the RFC asks reviewers to challenge

The architecture is open to critique at the **boundaries**, rather than only at the syntax of its APIs. In particular: does each Mix project earn its dependency cost? Can direct, pooled and attached workers remain interchangeable without conflating selection and ownership? Does the OTP tree isolate failures while preserving guest-resource truth? Are uncertainty, recovery evidence and handle lifetimes precise enough? Is the local authority tie-off sufficient for later BEAM distribution without speculative machinery?

Review the [decision record](decisions.md) alongside the diagrams, then consult the [Snakepit](https://github.com/nshkrdotcom/snakepit) and [SnakeBridge](https://github.com/nshkrdotcom/snakebridge) repositories for concrete interfaces and tests. The [validation record](validation.md) distinguishes architectural specifications, verified behavior, and outstanding integration gates. The existence of a skeleton or contract test is not proof that an unrun production path works.
