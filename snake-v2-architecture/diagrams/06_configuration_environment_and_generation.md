# 06 — Explicit configuration, environment compatibility and generation

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

## 1. Configuration architecture

```mermaid
flowchart TD
    Host[Explicit host configuration / Mix args / trusted file] --> V[Resolve canonical definitions / validate at owner]
    V --> Top[Runtime startup options and symbolic resolver]
    V --> Ctx[Context controls and requirements]
    V --> Env[Env.Spec and local resolution options]
    V --> Plan[Compiler plan options]
    V --> Pub[Explicit publication / integration arguments]
    Env --> Res[Env.Resolution]
    Res --> Obs[Observer child process]
    Res --> Launch[Guest launch profile]
    Pub --> Stage[Isolated content-addressed publication stage]
```

Both products follow the [configuration standard](../configuration.md): one owning definition/default per setting, explicit overlays, immutable resolved values, and no process rediscovery. Zero required custom OS environment variables. Do not replace them with pervasive global Application environment. Host-wide dependency settings use normal OTP configuration where necessary; integration Config files are explicit and isolated. Mix/Hex variables and ordinary OS conventions are not Snake configuration. Child-only overrides are supplied only when a foreign process needs them. No shell activation or undeclared interpreter fallback. No automatic installation during boot/compile. The normal source dependency graph is static; publication adaptation is a separate explicit build action.

## 2. Environment types and provider boundary

| Data | Owner | Meaning |
| --- | --- | --- |
| `Env.Spec` | Env | Explicit provider/interpreter intent, packages, lock and compatibility declaration |
| `Env.Resolution` | Env | Local resolved executable, evidence and explicit child environment overrides |
| `Env.Evidence` | Env | Portable facts with provenance; not certification |
| Preparation plan | Env provider | Explicit commands/options for later application-owned preparation |
| Observation environment | Compiler data schema | Interpreter/observer/API facts actually recorded |
| Compatibility approval | Env host policy | Specific deployment, authority (service epoch or worker fence) and operation-contract map approved for execution |

Provider names: `:existing`, `:venv`, `:uv`. `resolve` selects an explicitly given interpreter; `preparation_plan` describes explicit effects without running an installer. Existing interpreter path may be selected by absolute path or explicit PATH name. Rich provisioning, lock/hardware selection and diagnostics are implementation features behind this boundary.

Illustrative host configuration (source APIs):

```elixir
alias SnakeBridge.Env
{:ok, resolution} = Env.resolve(%Env.Spec{
  provider: :existing, python: "/opt/python/bin/python"
})
{:ok, profile} = SnakeBridge.Guest.profile(
  resolution: resolution, distribution: :installed,
  worker_id: "analysis-a", listen: "127.0.0.1:7443",
  token_file: "/run/secrets/worker.token", insecure_loopback: true
)
```

The named insecure loopback option is a local test exception; use TLS for remote workers. `profile` constructs command/args/env, not a process or installation. Installed guest uses isolated Python module launch. Bundled guest uses controlled child `PYTHONPATH` for the semantic and channel assets; Observer separately resolves its own assets. Runtime does not discover or prepare interpreters.

## 3. Portable generation, explicit deployment approval

```mermaid
flowchart TD
    OE[Observation evidence] --> P[Compiler Plan]
    P --> G["Generated descriptor: ABI + operation_id + interface_id"]
    P --> Surface["Reviewed public names, arities and conventions"]
    P --> BindingIndex["Release index from exact pair to binding_id"]
    OE --> H[Host Env.Compatibility / admission_policy]
    WF["Current authority (service epoch or worker fence) + deployment evidence"] --> H
    H --> A[Trusted Admission.Evidence + Admission.Grant]
    G --> R[Runtime]
    R --> Q[Operation.ref alongside independent hard requirements]
    Q --> Pool[Optional advisory selection filter]
    Pool --> E[Executor / Endpoint Admission.check]
    Q --> E
    A --> E
```

Generated code does not embed `generation_id`, mandatory observation-machine paths, platform, GPU labels or Python patch version into per-call descriptors. Each generated operation carries its language ABI, semantic lowering and independent `operation_id` and `interface_id`. `Env.Compatibility.approve/5` evaluates a deployment, current authority (`authority_id` and `authority_epoch` for a service, or full worker fence for a worker) and a verified map from each exact operation/interface pair to its binding ID against recorded evidence. At dispatch, the executor or worker `admission_policy` supplies current `Core.Admission.Evidence` and `Grant` to `Core.Admission.check/4`. Peer capability advertisements confer no permission, external isolation requirements refuse embedded execution, and missing or stale grants reject before dispatch. Scoped calls remain pinned, and cleanup is not blocked by ordinary deployment revocation.

Core uses bounded exact/nested-map matching rather than arbitrary package-version logic in Core. Host/Env decides policy; Endpoint verifies local admission, Guest enforces remote trust. Claims are not remote credentials or cryptographic attestation.

## 4. Pure compiler and immutable generation

```mermaid
flowchart TD
    Obs[Explicit bounded acquisition] --> Raw[Recorded observation and failure data]
    Raw --> IR[Pure normalization: semantic facts, availability and signatures]
    Sel[Explicit selections and namespace / ownership options] --> P[Canonical Plan]
    IR --> P
    P --> Id[Compiler identity + ABI + canonical plan digest to generation ID]
    P --> Emit[Pure source emitter]
    Id --> Emit
    Emit --> Write[Build writes new immutable output tree]
    Write --> Hash[File hashes and module/export inventory]
    Hash --> Man[generation/2 manifest committed last]
    Man --> Verify[Explicit verification / reproducibility]
    Verify --> Use[Host selects ordinary generated source]
```

`SnakeBridge.Build` is in Observer, not composition. Acquisition may inspect Python; compilation must not. Normalize observed/stub-only/missing/import/inspection availability without inventing shape or confusing documentation with runtime existence. Preserve native receiver binding, signature alternatives, defaults/omission, activity and provenance. Required selection is strict; explicitly optional missing entries may be omitted, stub-only entries require explicit allowance. `Compiler.plan/3` accepts explicit namespace, reserved modules and policy options. Metadata names and duplicate exports/path conflicts are rejected. Compiler identity `snakebridge.compiler/3` and ABI `snakebridge.abi/2` are explicit semantic identifiers, independent of OTP app owner/version. Use the explicit `snakebridge.plan.etf/2` plan encoding. Compute the generation ID before source emission; final output hashes are separate. No mutable current pointer or automatic rewrite of host modules. Manifest integrity, offline reproducibility, native export/ABI compatibility and origin/authorization are separate verdicts. Preserve semantic identity independently from provenance and deployment approval. Native export evidence requires native execution.

## 5. Independently deployed Python guest

```mermaid
flowchart LR
    SG[Canonical snakebridge_guest sources] --> Assembly[python/assemble.py]
    CH[Canonical snakebridge_channel sources] --> Assembly
    Proto[Pit canonical schema identity] --> Assembly
    Recipe[pyproject.toml] --> Assembly
    Assembly --> Tree[Self-contained staging tree]
    Tree --> Sdist[sdist]
    Tree --> Wheel[wheel]
    Sdist -. build .-> Wheel
    Wheel --> Deploy[Explicitly prepared Python environment]
```

Assembly copies canonical source into a generated stage, not a second maintained implementation. It includes schema identity, dependency declaration and entry point. Actual wheel/sdist build remains a separate qualification step. Observer, Compiler and BEAM tooling are not included in this Python artifact. Runtime guest paths remain independently resolved in source and projected forms. See [source graph](02_source_graph_and_weld.md) for asset owners and [validation](../qualification.md) for execution evidence.

## 6. Integration reuse feedback

The [ecosystem scaling strategy](../vision.md) adds a feedback loop at build and qualification time, not a runtime service or a new compilation hook.

```mermaid
flowchart LR
    D[Pinned library declaration] --> E[Bounded observation evidence]
    E --> P[Reviewed plan and exclusions]
    P --> A[Bindings, adapters and docs]
    A --> Q[Compile and native differential tests]
    Q --> R[Qualified profile evidence]
    Q -->|reusable gap| F[Shared frontend or backend improvement]
    F --> P
    Q -->|domain gap| G[Reviewed facade or exclusion]
    G --> P
```

Per-operation identity, generation, artifact integrity and deployment approval remain independent. The evidence ledger distinguishes discovery, emission, compilation and actual profile qualification. The next integration reuses improved tooling without gaining automatic authorization or compatibility. See [X qualification](../qualification.md#x--ecosystem-scale-and-integration-economics).

## Foundation refinement

The reviewed plan supplies the validated lowering records to emitters; do not reconstruct selections from observation. Explicit frontend adapters and distinct identity versions apply. See [foundations](../20261219/foundations.md).
