# Boundaries, roles and composition

## Four architectures

| View | Before Weld: source checkout | After Weld: delivered product | What does not follow from this view |
| --- | --- | --- | --- |
| Logical | Contract/value model, pool decisions, lifetime/channel effects; compiler IR/planner, Python semantics | Same contracts and dependency direction | A namespace is not a crash boundary. |
| Source/dependency | Tooling root plus `apps/snakepit`; tooling root plus `apps/snakebridge`; Bridge has an explicit sibling source path to Pit | Two ordinary flat Mix packages, Bridge → Pit by version requirement | Flattening does not remove an external product dependency or authorize copied modules. |
| Runtime/supervision | Host starts explicitly configured Runtime; per-pool ownership and restart relationships are in `runtime.ex` | Identical OTP application names and supervisor decisions | A Mix project is not a supervisor. Weld does not start, own or restart a guest. |
| Deployment | First deployment: one BEAM host, its local guest services and private sockets | Consumer installs both artifacts once into that BEAM; Python files resolved from each installed app's `priv` | A routable identifier does not make an object transferable; no remote execution is implemented. |

The top-level `mix.exs` files are development orchestrators, not library applications. `apps/` is the only product grouping. `build_support/` holds reproducible build/qualification logic; `lib/` is absent at the root. There are no empty `core/`, `runtimes/`, `protocols/`, `integrations/` or `packages/` groupings anticipating hypothetical projects. Tests and test-only probes stay with the product they falsify. A second real product would also live under `apps/`, with its own reason and closure; a separate grouping is earned only when it clarifies multiple real roles.

## Logical dependency direction

```mermaid
flowchart TD
  App["Consumer domain code"] --> Gen["Generated bindings"]
  App --> Dyn["Dynamic SnakeBridge facade"]
  Gen --> Lower["Language lowering"]
  Dyn --> Lower
  Lower --> Contract["Snakepit execution contract"]
  Contract --> Owner["Pool owner and pure model"]
  Owner --> Effects["Lifecycle and channel effects"]
  Effects --> Guest["Guest execution dialect"]
  IR["Selected observation and rich IR"] --> Plan["Binding plan and emitter"]
  Plan --> Gen
```

The diagram shows dependency/invocation responsibilities, not process counts. The Python guest dialect resides in SnakeBridge. Its communication/value SDK resides in Snakepit. At Python startup, the host explicitly configures these installed package roots and an adapter entrypoint; generic Snakepit code never imports `snakebridge_guest` by name. A second guest is a different dialect over the same neutral envelope. The compiler IR does not cross the execution wire.

Source gates reject `SnakeBridge` imports in Snakepit, runtime calls into `SnakeBridge.Compiler`, gRPC/process references in generated wrappers, and top-level tooling dependencies in product Mix files. The static gate is intentionally not represented as a compiler-enforced package boundary. The compiled consumer gate checks actual exported modules/application identities and private assets. A future measured violation can justify a stronger source boundary; it is not evidence to add five projects now.

## Every project and artifact earns its boundary

| Boundary | Independent reason | Cost accepted | Smaller/larger alternative |
| --- | --- | --- | --- |
| Snakepit product | A generic execution host has no need for binding generation or Python reflection | Its initial artifact ships the gRPC dependency closure even when used only for contract/compiler tests | A contract-only package would shrink a future remote caller, but that is not an initial deployment role. |
| SnakeBridge product | Separately useful language facade/compiler; release and guest dialect evolve above the runtime | Depends on Pit once; ships compiler BEAMs to dynamic-only callers | Welding Pit inside Bridge would duplicate the common contract when a consumer also installs Pit. |
| Each tooling root | Blitz workspace tasks, Weld projection and release qualification require maintainer dependencies | Two isolated root build/dependency directories, two ordinary product build/dependency directories | Putting tooling in product deps burdens every consumer; a global umbrella obscures independent products. |
| No further source Mix projects | Internal modules change together; no demonstrated independent compile/runtime dependency cone requires isolation | Namespace/import gates are softer than independent compilation | Splitting every concern still leaves one welded installed closure while adding locks, path deps and cross-project edits. |
| Exactly two published artifacts | Existing distinct consumers and one downward dependency | Release compatibility between envelope and dialect | No new shared-core artifact, standalone transport artifact, codegen artifact or Python SDK Hex package. |

The nominal four source Mix projects can produce four separate dependency resolutions/build trees, plus Weld's isolated qualification trees. Bridge's product build compiles its Pit path dependency in its own build. This duplicates some build work across independent products; it is real and documented. Do not share `_build` or compiler manifests between these projects to save that cost. A shared Hex download cache is compatible with isolated build roots. Root locks/product locks must be produced by actual resolution and committed by their owners; none was fabricated in this deliverable.

Weld has one root per artifact initially. It is used because the requested release process requires a canonical standalone projection and qualification record; it does not justify extra internal components. Native source Mix remains useful for ordinary development and tests. `:flat` is the minimum topology: there are no component `.app` callbacks to translate, no application-config aliases and no copied second runtime. If Weld were removed, the logical/runtime architecture would be the same. Its current benefit is release evidence and artifact isolation, not reducing the number of source applications.

## Actual closures and consumer costs

`apps/snakepit/mix.exs` declares gRPC 1.1.x, Mint 1.11+, Protobuf 0.17.1+ and Telemetry 1.4+. Mint is selected explicitly for the gRPC client; the initial profile does not start a BEAM gRPC server. Public package metadata places `grpc_core` beneath `grpc`; the core brings `googleapis`, `jason`, `protobuf` and `telemetry`, while Mint brings `hpax` and optionally a CA store. These are **expected declared edges**, not a resolved/compiled lock or a claim about total binary size. Optional Gun/server/native dependencies are not selected. The direct Protobuf and Telemetry edges are intentional future usages, not a second version or vendored implementation. Source metadata and tool version choices are linked in `evidence/external_sources.md`.

| Consumer/node role | Initial dependency closure and processes | Status / extraction trigger |
| --- | --- | --- |
| Generic local host | Snakepit + selected gRPC client closure; explicit Runtime, pools and guest services | Initial production design; external profile unimplemented. |
| Dynamic Bridge application | Bridge → Pit closure, one configured Runtime; no Bridge owner processes | Initial composition. |
| Binding compiler/CI only | Same installed Bridge/Pit closure; pure compilation/plan/check needs no Runtime or Python process | Offline use is supported by architecture; a materially expensive build-only closure could earn a source/package split. |
| Consumer using both products explicitly | One Snakepit dependency selected once plus Bridge | Mandatory detached coexistence gate; no vendored shared modules. |
| Thin remote BEAM caller | Would need values/client without local gRPC worker dependencies or OS launch code | Deferred role. Requires remote authentication/deadline/settlement contract and measured benefit before extracting a client package. |
| Python-only guest distribution | Private `snakepit_guest` and `snakebridge_guest` Python roots from their owning installed apps | Initial deploy is bundled; standalone wheel/release ownership deferred until independent consumers exist. |
| Embedded Python/NIF or remote service | Different fault/lifetime/authority guarantees | Separate qualified profile only; not a switch that preserves local containment claims. |

## Supervision belongs to the host

For a finished enterprise host, the application has a dedicated foreign-execution infrastructure branch. That branch owns the single upstream `GRPC.Client.Supervisor` and then Snakepit Runtime, with `:rest_for_one` ordering. Domain services, exporters and unrelated databases are peers under the host's normal fault partitioning. An application already using that gRPC singleton must supply it once and explicitly share it; Snakepit must not create a second supervisor with the same globally registered upstream name or silently adopt a process it does not own. Channel loss still settles each affected attempt as unknown and retires its worker. This gRPC integration is not exercised by the closed skeleton.

Within Runtime, registry → pools use `:rest_for_one`; pool units use `:one_for_one`; each unit has custodian → cohort with `:rest_for_one`; the cohort's worker supervisor, task supervisor and coordinator use `:one_for_all`. Registry loss invalidates dependents. One pool coordinator loss invalidates that pool epoch and its scopes. Custodian survives ordinary cohort resets to retain debts; custodian loss requires reconciliation before replacement capacity is admitted. The exact tree is executable in `lib/snakepit/runtime.ex` and is not re-specified as a second declarative tree here.

The task supervisor is for bounded effect operations that must not block the coordinator (connection/cleanup/start handshakes and host callbacks). It is not a second queue or a second source of worker truth. Each worker incarnation is a temporary child of the dynamic worker supervisor. It owns one channel and immutable route. An automatic restart cannot authorize a replacement. Production worker/channel effects are still closed. The skeleton has real ownership/process tests for what exists and pure transition tests for the effect protocol; it does not disguise test workers as production execution.

## Ecosystem ownership

Execution Plane and CLI subprocess tools already address generic OS execution. The public `execution_plane_process` dependency list includes erlexec, execution_plane, ground_plane_contracts, Jason and Telemetry. The researched public material did not establish the exact durable, launch-scoped containment and absence contract required here. Therefore this design does not import that whole authority/placement stack speculatively, nor create a competing general-purpose process library. The initial provider is a narrow adapter to existing systemd ownership. A future Execution Plane adapter replaces that one lifetime owner if it meets the same receipts/recovery tests; it must not be layered as a second launcher/reaper around it. [Historical context: `snake20261128.zip::snake/historical_designs/02_joint_rebuild/ecosystem_research/ARCHITECTURE.md`; external evidence: `evidence/external_sources.md`.]

Model leases, GPU placement, Crucible traces, application policy, workflow durability, distributed discovery and media schemas remain with their existing domain owners. Snakepit carries execution and resource facts; SnakeBridge carries guest language facts. Neither implements another model-serving platform, distributed scheduler, tensor compiler or generic file service. The Med examples justify explicit source/build/deployment boundaries, not copying their domain structures or project counts. [Sources: `med_ex-20261128-112000(1).zip::guides/technical_contract.md`; `med_fabric-20261128-112000(1).zip::apps/preview/guides/isolation_model.md`.]
