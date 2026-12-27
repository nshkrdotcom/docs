# 06 — Explicit configuration, environment compatibility and generation

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

## Current source — reviewed binding and target release

```mermaid
flowchart TD
    Input["Module scope, conversion policy and locked inputs"] --> Py["Live Python signatures, annotations and adjacent or installed stubs"]
    Input --> Rs["Cargo library roots, public modules and named re-exports"]
    Py --> P["LinkedFrontend and OperationIR"]
    Rs --> P
    P --> Review["Preferred or full selection, public API, blockers and plan ID"]
    Review -->|Ambiguous route or missing conversion| O["Explain omissions and block explicit requests"]
    Review --> Emit["Checked Static emission"]
    Emit --> W["PythonExamples or RustExamples"]
    W --> Client["Compile with Runtime and Pit Core"]
    Emit --> X["Approved export table and native dispatch"]
    X --> N["Shared preparation verifies interpreter and observer or Cargo units and binary"]
    W --> Seal["Explicit target sealing"]
    X --> Seal
    N --> Seal
    Seal --> M["Immutable manifest.json / wrapper.ex / exports.json"]
    Seal --> L["Separate trusted installation binding"]
    M --> V["Launch.resolve: verify target, exact manifest pin and contents"]
    L --> V
    V --> G["Approved launch profile and installed catalog"]
    G --> E["Snakepit Worker.Guest"]
    E --> H["Python verifies loaded source evidence before readiness or Rust uses compiled dispatch"]
```

The [example generator](https://github.com/nshkrdotcom/snakebridge/blob/main/examples/generate.exs) produces a client and export table for each language. The Rust build also gets a generated entry point. The client-only branch ends at compilation. Launch verifies the wrapper and exports again as part of the selected release.

Preparation uses Observer, Env and Compiler outside the runtime. The target manifest's exact SHA-256 is the deployment pin; export-table hash is the release identity. Schema 1 is not compiler `generation/2`. Local binding paths are distinct from the portable artifact; remote launch uses an approved agent profile and matching target exports. `Launch.profile/3` selects and validates through `Launch.resolve/1`; Direct resolves again before acquisition. The linked Python guest imports selected modules before their source identity check; this is not pre-import safety or whole-environment attestation. No runtime import observation, build, package installation or mutable generation pointer. The application explicitly chooses a generated directory and custody provider.

**Extended build and compatibility design.** The following sections retain portable generation, general evidence/approval policy, independent package distribution and larger coverage goals. Dedicated generated Guest admission uses installed local approval; exact dynamic grants apply to the separate policy-enabled profiles.

## 1. Configuration architecture

```mermaid
flowchart TD
    Host["Explicit host configuration / Mix args / trusted file"] --> V["Resolve canonical definitions / validate at owner"]
    V --> Top["Runtime startup options and symbolic resolver"]
    V --> Ctx["Context controls and requirements"]
    V --> Env["Env.Spec and local resolution options"]
    V --> Plan["Compiler plan options"]
    V --> Pub["Explicit publication / integration arguments"]
    Env --> Res["Env.Resolution"]
    Res --> Obs["Observer child process"]
    Res --> Launch["Guest launch profile"]
    Pub --> Stage["Isolated content-addressed publication stage"]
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

For the [Linux consumer](../initial-build.md), resolve an explicit interpreter and prepare the environment before launch. The approved profile contains language, absolute executable and exports paths, export digest and executable hash. Direct starts Python in isolated mode. The Observer runs only during explicit preparation. The linked path needs no listener or bearer credentials.

## 3. Portable generation, explicit deployment approval

```mermaid
flowchart TD
    OE["Observation evidence"] --> P["Compiler Plan"]
    P --> G["Generated pair and semantic input"]
    P --> Surface["Reviewed public names, arities and conventions"]
    P --> Index["Approved release definitions"]
    G --> Pool["Optional advisory selection"]
    Pool --> E["Selected execution authority"]
    G --> E
    Index --> E
    E --> Route["Validate input and construct native dispatch"]
    Route --> Policy["Host admission policy"]
    Principal["Attested caller"] --> Policy
    Policy --> A["Verify evidence and grant"]
    A --> Send["Guest independently verifies export"]
    Send --> Assess["Authority assesses before reuse"]
```

Generated code does not embed `generation_id`, mandatory observation-machine paths, platform, GPU labels or Python patch version into per-call descriptors. The invocation carries the pair and input. Only the selected definition supplies ABI and native lowering. `Env.Compatibility.approve/5` evaluates a deployment, current authority (`authority_id` and `authority_epoch` for a service, or full worker fence for a worker) and a verified map from each exact operation/interface pair to its binding ID against recorded evidence. At dispatch, the executor or worker `admission_policy` supplies current `Core.Admission.Evidence` and `Grant` to `Core.Admission.check/5`. Peer capability advertisements confer no permission, external isolation requirements refuse embedded execution, and missing or stale grants reject before dispatch. Scoped calls remain pinned, and cleanup is not blocked by ordinary deployment revocation.

Core uses bounded exact/nested-map matching rather than arbitrary package-version logic in Core. Host/Env decides policy; Endpoint verifies local admission, Guest enforces remote trust. Claims are not remote credentials or cryptographic attestation.

## 4. Pure compiler and immutable generation

```mermaid
flowchart TD
    Obs["Explicit bounded acquisition"] --> Raw["Recorded observation and failure data"]
    Raw --> IR["Pure normalization: semantic facts, availability and signatures"]
    Sel["Explicit selections and namespace / ownership options"] --> P["Canonical Plan"]
    IR --> P
    P --> Id["Compiler identity + ABI + canonical plan digest to generation ID"]
    P --> Emit["Pure source emitter"]
    Id --> Emit
    Emit --> Write["Build writes new immutable output tree"]
    Write --> Hash["File hashes and module/export inventory"]
    Hash --> Man["generation/2 manifest committed last"]
    Man --> Verify["Explicit verification / reproducibility"]
    Verify --> Use["Host selects ordinary generated source"]
```

`SnakeBridge.Build` is in Observer, not composition. Acquisition may inspect Python; compilation must not. Normalize observed/stub-only/missing/import/inspection availability without inventing shape or confusing documentation with runtime existence. Preserve native receiver binding, signature alternatives, defaults/omission, activity and provenance. Required selection is strict; explicitly optional missing entries may be omitted, stub-only entries require explicit allowance. `Compiler.plan/3` accepts explicit namespace, reserved modules and policy options. Metadata names and duplicate exports/path conflicts are rejected. Compiler identity `snakebridge.compiler/4` and ABI `snakebridge.abi/2` are explicit semantic identifiers, independent of OTP app owner/version. Use the explicit `snakebridge.plan.etf/2` plan encoding. Compute the generation ID before source emission; final output hashes are separate. No mutable current pointer or automatic rewrite of host modules. Manifest integrity, offline reproducibility, native export/ABI compatibility and origin/authorization are separate verdicts. Preserve semantic identity independently from provenance and deployment approval. Native export evidence requires native execution.

## 5. Independently deployed Python guest

```mermaid
flowchart LR
    SG["Bridge Python handler"] --> Deploy["Prepared environment"]
    CH["Neutral Pit guest SDK"] --> Deploy
    Workload["Approved library"] --> Deploy
    Deploy --> Guest["Isolated interpreter"]
    Exports["Reviewed export table"] --> Guest
```

Install the two SDKs and workload explicitly. Observer and Compiler stay outside the guest. Check [source ownership](02_source_graph.md) and [qualification](../qualification.md) separately for deployed packages.

## 6. Integration reuse feedback

The [ecosystem scaling strategy](../vision.md) adds a feedback loop at build and qualification time, not a runtime service or a new compilation hook.

```mermaid
flowchart LR
    D["Pinned library declaration"] --> E["Bounded observation evidence"]
    E --> P["Reviewed plan and exclusions"]
    P --> A["Bindings, adapters and docs"]
    A --> Q["Compile and native differential tests"]
    Q --> R["Qualified profile evidence"]
    Q -->|reusable gap| F["Shared frontend or backend improvement"]
    F --> P
    Q -->|domain gap| G["Reviewed facade or exclusion"]
    G --> P
```

Per-operation identity, generation, artifact integrity and deployment approval remain independent. The evidence ledger distinguishes discovery, emission, compilation and actual profile qualification. The next integration reuses improved tooling without gaining automatic authorization or compatibility. See [X qualification](../qualification.md#x--ecosystem-scale-and-integration-economics).

## Foundation refinement

The reviewed plan supplies the validated lowering records to emitters; do not reconstruct selections from observation. Explicit frontend adapters and distinct identity versions apply. See [foundations](../20261219/foundations.md).
