# Foundational refinement: semantic contracts and ecosystem composition

> **Status:** original December 19 design amendment with current-source corrections. See the [current source baseline](../current-state.md) for the latest inspected implementation and qualification boundaries; retain the design targets beyond that subset.


**[D-43–49 · Foundation freeze](../foundation-freeze.md)** · Dedicated local Sub Direct copied calls rely on installed catalog approval. The per-request Evidence and Grant flow below applies to dynamic authorization. Concurrent sessions use independent exchange and lane limits.


**[D-40–42 · Execution authority, late lowering and principals](../execution-authority.md)**

[Architecture](../README.md) · [Decisions](../decisions.md) · [Vision](../vision.md) · [Qualification](../qualification.md)

These decisions govern both repositories. They preserve operation identity, explicit contexts, pure compilation and causal settlement. See the [current source build](../initial-build.md) for the supported development subset. Proposed profiles need separate qualification.

See the [architecture review](architecture-review.md) for the authority boundaries, failure cases and remaining conditions on these decisions.

## Priority register

| Priority | Decision | Design direction | Deferred |
|---|---|---|---|
| 1 Critical | D-17 canonical operation IR | One reviewed plan supplies validated projections to emitters | Rich type projections; complete evidence acquisition |
| 2 Critical | D-18 operation-bound admission | `Invocation.ref`, principal-bound request grant, trusted evidence and host-selected mode | Automated distribution of trusted tables, typed receiver admission and external backend qualification |
| 3 Critical | D-19 resource lifetime domains | `Scope` and `Handle` use `domain_id` and `domain_epoch`; worker adapter maps real worker identity | Native-local resource execution, typed portable resources, multiple domains |
| 4 Very high | D-21 frontend extension | Trusted compiler frontend and runtime ABI adapter seams | New languages, generic resolution/build adapters |
| 5 Very high | D-20 semantic type vs representation | Control-plane Value; optional local-resource and transfer-spec design shapes | Actual bulk, zero-copy, GPU and shared memory |
| 6 Very high | D-22 identity | Origin/item/projection identity, semantic interface hash, pair membership | Verified origin resolution, arbitrary specializations and semantic migration tooling |
| 7 Very high | D-23 integration packages | Recipe and package-manifest design shapes; canonical dependencies | Publication graph qualification, signing, distribution, registry |
| 8 High | D-24 lifecycle semantics | Profile intent shapes, typed Rust settlement; dynamic-only durable prototype | Contract-bound durable admission, streams, richer cancellation |
| 9 High | D-25 requirements and capacity | Conjunction of hard constraints; reservation design shape | Real capacity algorithms and profile-specific checks |
| 10 High | D-26 contribution and upgrade | Version-scoped recipe and pair-diff model | Full recipe execution, upgrade classifier and measured integration economics |

## 1. Compiler: a reviewed plan is the authority

Resolution, observations and recipes remain build-side evidence. `Compiler.OperationIR` holds origin, upstream item, projection, language ABI, kind, boundary semantics and validated native lowering. The shared selection/review plan holds the selected projections, names, provenance and excluded candidates. `Surface.plan` produces the authoritative in-memory plan; `Surface.review` is its public review view. `Surface.emit(plan, expected_id)` checks the pin and feeds those selected records directly to `Frontend.emit`, not the original observation. The low-level Python and Rust explicit-selection entry points project once into the same IR; they are convenience entry points, not a second semantic authority. The Python emitter's `planned_python` groups validated records without re-observation. Rust emitter consumes validated Rust projections. All emitters derive interface identities from the IR. Independent output checks are still necessary; a matching hash alone is not qualification.

```mermaid
flowchart TD
    Resolve["Explicit resolution and evidence"] --> Front["Trusted language frontend"]
    Front --> IR["Canonical boundary operation IR"]
    IR --> Plan["Selection and pinned reviewed plan"]
    Plan --> Elixir["Elixir source and typespecs"]
    Plan --> Native["Native dispatch or export table"]
    Plan --> Docs["Docs and coverage"]
    Plan --> Manifest["Generation and artifact manifest"]
```

The IR is not a universal source AST. Python descriptors, omissions, ordered kwargs and unknown evidence remain language specific; Rust owns concrete signatures and native ownership. The current subset is bounded dynamic Python module calls and owned Rust scalar calls. No promise of complete generic specialization, rich records, resource type lowering or safe automatic Python reflection. Contract-bound generated receiver routes stay blocked in the ledger until scoped receiver authority is defined and qualified. Dynamic trusted Python retains its separate scope semantics.

### Identity and extension

| Layer | Stable meaning |
|---|---|
| Library family | Explicit canonical origin, independent of Cargo local alias or deployment path; unresolved origins are local-only |
| Upstream item | Canonical item path within that family; different aliases unify only with evidence |
| Projected operation | Item, kind and projection/specialization identity; direct by default, shared only by qualified mapping |
| Interface | Canonical operation semantics, independent of ABI, docs and public names |
| Binding | Exact pair, native ABI, origin, item, projection, kind, semantics and lowering |
| Public surface | Elixir names, arities, typespec and argument conventions; review separately |
| Review / generation | Exact selected plan, provenance and semantic options |
| Artifact / deployment | Actual bytes, resolution and qualified target; host approval separately |

`snakebridge.operation/3`, `snakebridge.interface/4` and `snakebridge.binding/1` are new greenfield identity algorithms; `snakebridge.surface/2`, `snakebridge.compiler/4` and `snakebridge.plan.etf/2` identify revised planning. An approved deployment maps each exact pair to one binding. Reject duplicates before indexing. See [D-36](../contract-ownership.md). No silent equivalence across origins, specializations or backends. The origin field is declared evidence, not authenticated ownership. A package publication must establish canonical family, provenance and namespace rights; no inferred origin is sufficient.

`Compiler.Frontend` supplies inventory and native emission using trusted explicitly selected build adapters. The shared planner owns selection, collision detection and pins; the current build command still provides Python/Rust resolution and observation. New frontends must implement resolution, evidence, lowering, build description and qualification at explicit build boundaries; no runtime package discovery or module names synthesized from untrusted data. Direct `Runtime.Frontend` profiles use an explicit ABI map. Generated invocations use authority-installed definitions for lowering and assessment. The existing Python-specific resource/cursor convenience APIs remain profile-specific. `Direct.connect_profile` is an explicit trusted profile seam, not automatic language discovery.

## 2. Execution: identity is not authorization

`Core.Invocation.ref` identifies the selected operation and interface. The host definition emits `Core.Operation.ref` with the same pair. Only explicit direct profiles use nil. It identifies the semantic operation actually dispatched. Requirements never supply another operation identity. The backend verifies namespace/name, actual arguments and receiver/resource binding against its approved dispatch definition and current policy. A grant over the exact request must not be minted simply because the request contains an approved pair. Evidence is supplied by the host from its trusted deployment, not self-reported peer capabilities. `Admission.check(request, authority, access, evidence, grant)` is a pure comparison, not cryptographic authentication or a substitute for dispatch verification. Grant matches the selected binding for referenced calls, current authority, deployment and exact request including scope, payload, attempt and requirements. The chosen backend owns the actual route and physical admission; worker Endpoint implements this for its profile. Host grants and requirements do not travel as remote credentials.

| Mode | Rule |
|---|---|
| Contract-bound | Default. Reject ordinary nil-ref calls. Require verified dispatch correspondence and current host policy grant. |
| Trusted dynamic | Explicit opt-in on a separate connection. The host chooses this trust boundary because raw reflection is not an untrusted service. A referenced call or external-isolation requirement still needs approval. If a host policy is configured, ordinary calls need its grant. |
| Resource control / cleanup | Separate scoped control action, not arbitrary user payload under a cleanup label. Existing ownership/fences remain mandatory. Revocation of ordinary work cannot strand authorized cleanup. |

For Python contract-bound module dispatch, the guest must have the explicitly supplied trusted export table and verify the pair and actual route before reflective work. Missing tables, generated receiver calls and unsupported custom dispatch with a ref refuse. The development consumer stages the reviewed Python table explicitly. For agent execution, pin the target executable and argument list in the approved profile and supply the matching table and generated module to the controller. Automatic distribution remains future work. A local executor must enforce the same admission responsibilities according to its own authority. A host-side exact grant alone is not proof of guest code integrity. The trusted BEAM VM is not a hostile-code sandbox.

In PG2 the selected operation contains an explicit `ref` (null or exact two-string map); scope/handle resource-domain fields replace worker fields in these resource shapes only. Transport session fences still use real worker/incarnation IDs. Python descriptor ABI 2 and Rust ABI 1 remain separate; old body/identity versions are intentionally unsupported in the source build. Compatibility claims require qualification, not version labels.

## 3. Resources and representation

Resource authority comprises authority ID/epoch, resource lifetime domain ID/epoch, owner, scope ID/generation, resource identity and profile discriminator. In the worker profile `Worker.ResourceDomain` projects the existing real worker and incarnation into the domain. No synthetic worker identity is required for a native-local resource or an independent service. A portable handle is inert; possession is not access. `Scope.pool` is optional profile routing data, never authority. The initial resource route is one compatible scope/domain per invocation. Cross-domain combination and migration are refused unless separately specified. The profile defines type and access checks; the existing portable `kind` is not a complete native type system. Typed native resources require further explicit type, ownership and lifetime contracts.

`Core.Value` is the bounded copied control plane (plus portable inert references). It is not a universal memory model. `DataPlane.LocalResource` carries a local token, domain and type identity; it must never be encoded or forwarded as a portable value. `TransferSpec` records a future profile's format, maximum bytes, locality, ownership, synchronization and release contract, not a transfer receipt. Semantic types are independent of representation. A future Arrow record batch, device tensor or frame may use an approved representation only if its contract preserves meaning, bounds and ownership. No implicit copies, remote pointer, migration, materialization, global object registry or mandatory data plane.

## 4. Lifecycle and requirements

Share operation reference, requirements, authority, correlated causal evidence and rejected/completed/unknown semantics, not one lifecycle mechanism. Unary invokes settle once; streams have open, delivery, credit, gaps, revocation and terminal obligations; resources have scoped publication and cleanup; jobs have durable acceptance and later execution. `Core.ExecutionProfile` design shapes capture separate Reservation, StreamIntent and DurableIntent. The Rust SDK distinguishes pre-dispatch rejection, completed success/semantic failure and unknown; transport loss is assessed by the host/binding. A deadline or cancellation is not rollback or proof of physical cessation.

Durable admission must declare submission, dispatch or both approval points and revocation semantics. Persist operation, requirements and policy identity, not a live host grant; later dispatch uses a fresh attempt and current applicable authority. No silent replay after ambiguous effects. The future standalone SQLite prototype, excluded from active QC, is **trusted dynamic only**; referenced jobs refuse and current schema is 4, no migration implied. Streaming admission, typed resources and durable authorization remain separate future contracts, not features of invoke-only backends.

`Requirements.combine/2` conjoins hard constraints; nil is unconstrained, conflicting exact values or disjoint approved fences reject. Host and operation constraints must not silently replace each other; the eventual resource and deployment policy supply their own constraints. Structural suitability and preferences may inform routing. Availability snapshots are not permission or reservation; selected backend proves final capacity and authorization before effects. The current implementation has limited nested predicates and isolation; quantitative capacity, locality, affinity and transfer budgets require separately typed profile contracts. A copied scalar operation need not instantiate a scheduler.

## 5. Ecosystem distribution and contributions

Generated integration packages own their declared namespaces and explicit public surface. They depend on canonical Bridge Runtime and Pit Core contracts, not on Full, a transport or observers. Independent consumers can compose packages; incompatible interfaces use deliberate namespaces and guest closures. Multiple packages may share an approved native release only when dependency resolution, dispatch identity, names and resource ownership remain coherent. No implicit combining incompatible native versions, runtime installation or download-and-execute. D-45 fixes one package per reusable application. Detached consumer qualification remains open.

`Compiler.Integration.Recipe` describes scoped evidence, selection, specializations, reusable mappings, facades, unsupported reasons, provenance and license. `PackageManifest` declares namespace owner, library origin, operation pairs, runtime contract, source/docs digests, native artifacts, dependency closures and qualification. These are design shapes, not ready-to-publish manifests. A recipe is not authorization. Version-scoped reusable semantic mappings belong to the shared compiler; native domain semantics remain in explicit facades. Pair diff distinguishes added/removed/unchanged interfaces; a richer upgrade classifier must compare compatible public surfaces, docs, semantic changes, resolution and artifact changes, and require independent approval. No central service is required.

## 6. Boundaries and next gates

The architectural forcing functions are: small Rust copied call; image resource; Polars-style bulk; Glim affinity and revocable stream; DSPy resource calls; local NIF; independent service; durable job; two independently published integrations; hypothetical C++ frontend. They are design cases, not completed demonstrations. Preserve the existing minimum release acceptance separately from ecosystem expansion. Use [foundation qualification scenarios](../qualification.md#foundation-architecture-conformance-not-run) before claiming support. No builds, tests, native toolchain runs, package publishing, live transport or runtime evidence are part of this revision.
