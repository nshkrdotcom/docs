# 06 — Explicit configuration, environment compatibility and generation

**Reading guide:** functional and state diagrams specify target contracts; the source alignment note identifies the current implementation subset and proof limits.

[Architecture index](../README.md) · [Decisions](../decisions.md)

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
| Compatibility approval | Env host policy | Specific generation and current worker fence approved for execution |

Current provider names: `:existing`, `:venv`, `:uv`. `resolve` selects an explicitly given interpreter; `preparation_plan` describes explicit effects without running an installer. Existing interpreter path may be selected by absolute path or explicit PATH name. Rich provisioning, lock/hardware selection and diagnostics are implementation features behind this boundary.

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
flowchart LR
    OE[Observation evidence] --> P[Compiler Plan]
    P --> G[Generated descriptor: ABI + generation ID]
    OE --> H[Host Env.Compatibility policy]
    WF[Current worker / epoch / incarnation / session evidence] --> H
    H --> A[Approved fences per generation]
    A --> C[Context.generation_approvals]
    G --> R[Runtime]
    C --> R
    R --> Q[Neutral requirements with approved fence intersection]
    Q --> Pool[Optional selection filter]
    Pool --> E[Endpoint final admission]
    Q --> E
```

Generated code does not embed mandatory observation-machine paths, platform, GPU labels or Python patch version. It carries ABI 2, exact semantic lowering information and generation identity. Host policy may approve the same generation on several environments. `Env.Compatibility.approve/4` uses the generation, current endpoint fence and evidence; `approvals/1` builds generation-to-fences data. A Context with `generation_approvals:` enforces the generation match, and Runtime intersects with any explicit approved fences. If policy is omitted, structural-only execution is permitted; that is not evidence of compatibility. Host refreshes approvals when evidence/policy changes. Current fence includes authority, epoch, worker, incarnation and session; stale approval cannot select a new incarnation silently. Scoped calls remain pinned, and cleanup is not blocked by ordinary suitability constraints.

The source implements bounded exact/nested-map matching rather than arbitrary package-version logic in Core. Host/Env decides policy; Endpoint verifies local admission, Guest enforces remote trust. Claims are not remote credentials or cryptographic attestation.

## 4. Pure compiler and immutable generation

```mermaid
flowchart TD
    Obs[Explicit bounded acquisition] --> Raw[Recorded observation and failure data]
    Raw --> IR[Pure normalization: semantic facts, availability and signatures]
    Sel[Explicit selections and namespace / ownership options] --> P[Canonical Plan]
    IR --> P
    P --> Id[Compiler identity + ABI + plan digest -> generation ID]
    P --> Emit[Pure source emitter]
    Id --> Emit
    Emit --> Write[Build writes new immutable output tree]
    Write --> Hash[File hashes and module/export inventory]
    Hash --> Man[generation/2 manifest committed last]
    Man --> Verify[Explicit verification / reproducibility]
    Verify --> Use[Host selects ordinary generated source]
```

`SnakeBridge.Build` is in Observer, not composition. Acquisition may inspect Python; compilation must not. Normalize observed/stub-only/missing/import/inspection availability without inventing shape or confusing documentation with runtime existence. Preserve native receiver binding, signature alternatives, defaults/omission, activity and provenance. Required selection is strict; explicitly optional missing entries may be omitted, stub-only entries require explicit allowance. `Compiler.plan/3` accepts explicit namespace, reserved modules and policy options. Metadata names and duplicate exports/path conflicts are rejected. Compiler identity `snakebridge.compiler/2` and ABI `snakebridge.abi/2` are explicit semantic identifiers, independent of OTP app owner/version. Use the explicit `snakebridge.plan.etf/1` plan encoding. Compute the generation ID before source emission; final output hashes are separate. No mutable current pointer or automatic rewrite of host modules. Manifest integrity, offline reproducibility, native export/ABI compatibility and origin/authorization are separate verdicts. Preserve semantic identity independently from provenance and deployment approval. Native export evidence requires native execution.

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

Assembly copies canonical source into a generated stage, not a second maintained implementation. It includes schema identity, dependency declaration and entry point. Actual wheel/sdist build remains a separate qualification step. Observer, Compiler and BEAM tooling are not included in this Python artifact. Runtime guest paths remain independently resolved in source and projected forms. See [source graph](02_source_graph_and_weld.md) for asset owners and [validation](../validation.md) for execution evidence.

### Current generation and deployment mechanisms

The source uses `snakebridge.compiler/2`, `snakebridge.abi/2`, `snakebridge.plan.etf/1` and `snakebridge.generation/2`. Build requires explicit namespace and reserved-module inventory, publishes a new generation directory with manifest last, and provides structural/pinned-context and reproducibility checks. Env resolves an explicit interpreter or accepts an explicit Resolution; operator-attested facts are not actual import/approval evidence. Bundled and installed guest paths are isolated; independent artifact assembly compares canonical protobuf descriptor and service mapping. The complete configuration inventory, immutable approval policy identity and revocation, canonical generation coverage and detached distribution qualification remain open. See [configuration](../configuration.md), [current interfaces](../current-interfaces.md#6-generation-environments-and-release-artifacts) and [R12–R14](../remediation-plan/03-generation-deployment-qualification.md).
