# 02 — Source graph and Weld composition

[Architecture index](../README.md) · [Architecture contracts](../decisions.md)

The source graph is an enforced architectural boundary. Dependency arrows below point **from dependent to dependency**. They are not call-flow arrows. Product composition, process topology and public distribution identity are separate decisions.

## 1. Repository roots

Each repository has a tooling root, a Lite starter and a Full composition. Lite and Full must coexist in one consumer dependency graph with one canonical owner per shared OTP app, module and private asset. Current flat Weld projections remain isolated Full research fixtures only and are blocked from release publication. See [source roots and release constraints](../20261219/lite.md). Python distribution and Rust guest builds have their own artifact identities.

## 2. Source dependency graph

```mermaid
flowchart TD
    subgraph Pit[Snakepit]
        SP[snakepit composition] --> CORE[snakepit_core]
        SP --> W[snakepit_worker]
        PL[snakepit_lite] --> CORE
        PL -. optional endpoint .-> W
        SP --> M[snakepit_managed]
        M --> W
        SU[snakepit_sub] --> W
        SU --> Sub
        SP --> P[snakepit_pool]
        SP --> G[snakepit_grpc]
        W --> CORE
        P --> CORE
        G --> CORE
        SP --> T[Telemetry]
        G --> GD[gRPC dependencies]
    end
    subgraph Bridge[SnakeBridge]
        SB[snakebridge composition] --> RT[snakebridge_runtime]
        BL[snakebridge_lite] --> RT
        BL --> PL
        SB --> SP
        SB --> CH[snakebridge_channel]
        CH --> RT
        CH --> EN
        SB --> CP[snakebridge_compiler]
        SB --> EN[snakebridge_env]
        SB --> OB[snakebridge_observer]
        OB --> EN
        OB --> CP
    end
    RT --> CORE
```

Core, Worker and Pool have no third-party dependencies (Worker/Pool depend on Core). Compiler and Env are independent of other product components. Observer has no Pit or Runtime edge. Runtime does not import Worker, Pool, gRPC, Env or Compiler. The composition can call a standard Pit executor if the host explicitly includes it; the host supplies the executor explicitly. The emitter prints a public Runtime API call as source text; it does not compile against that API. Binding ABI and environment approvals are data boundaries, not reasons for another Mix project.

## 3. Tooling and semantic component responsibilities

| Component | Dependency boundary |
| --- | --- |
| `snakebridge_env` | Resolve and plan a Python environment or approve compatibility without starting workers, importing Compiler, or loading Runtime. |
| `snakebridge_observer` | Effectful acquisition and build tooling depend on Env and pure Compiler only. Own `SnakeBridge.Build`, generation tasks and observer assets. |
| `snakebridge_compiler` | Offline normalization, Plan and emission remain independent of all filesystem/process effects. |
| `snakebridge_runtime` | Pure lowering and semantic execution APIs need Core only, not tooling. |

No separate ABI application, telemetry application or resource application is required. Source-level boundaries preserve independent testing/usage; a flat Hex product intentionally contains its component closure.

## 4. Publication adaptation with no dependency-mode variable

```mermaid
flowchart LR
    PC[Pit source graph] --> PW[Weld flat projection]
    PW --> PH[Public snakepit / one OTP app]
    BC[Bridge authored graph] --> ST[Content-addressed isolated publication stage]
    ST --> BW[Weld flat projection]
    BW --> BH[Public snakebridge / one OTP app]
    BH --> PH
    ST -. explicit external dependency substitution .-> PH
```

The authored Runtime `mix.exs` has a fixed dependency `{:snakepit_core, path: "../../../snakepit/core/snakepit_core"}`. Bridge `scripts/prepare_publication.py` creates a new content-addressed stage beneath `.publication/`, substitutes exactly that declaration with `{:snakepit, "~> 1.0.0"}`, and checks authored staged files on reuse. The authored checkout remains unchanged. The root wrapper invokes actual Weld with the staged root. This is an explicit source adaptation, not an unsupported manifest key, app alias, environment selector or `MIX_ENV`-based product switch. Publication qualification exercises actual Weld projection and native consumers.

The two flat manifests select `core/snakepit` and `apps/snakebridge` as isolated Full research fixtures only; shipping releases must preserve canonical shared-leaf ownership across Lite and Full rather than publishing overlapping flat closures. Blitz/Weld remain tooling-only. Projection guards exclude all private component application identities from the fixture closure. Detached consumers must observe public app identities only, correct asset ownership, one copy of neutral modules, and ordinary public version constraints.

### Research question for the first weld

Can the release check preserve Runtime's Core-only dependency after staging
makes the entire public Snakepit application visible? A direct Runtime call to
`Snakepit.Core.Request.validate/1` should pass. A direct call to
`Snakepit.Worker.Endpoint` should fail even when that module resolves. G03
runs on the staged graph, so passing it alone cannot establish this property.

Compare checking static references during the projected compilation with using
Boundary in the calling native project. Boundary supports cross-application
rules when configured explicitly. The flat project has its own compiler list,
so qualification would need to exercise the chosen rule on the projected
sources as well. Weld's file ownership inventory is one possible way to
identify Runtime callers. This is a design question for release qualification.
[Boundary external dependencies](https://hexdocs.pm/boundary/Boundary.html#module-external-dependencies)

## 5. Asset ownership and packaging

| Asset | Authoritative source directory | Flat or installed destination |
| --- | --- | --- |
| Canonical `snakepit_channel.proto` | `snakepit/extensions/snakepit_grpc/priv/proto/` | Pit `priv/proto/` |
| Python semantic guest | `snakebridge/core/snakebridge_runtime/priv/python/snakebridge_guest/` | Bridge `priv/python/snakebridge_guest/` or installed Python package |
| Python gRPC channel and generated wire bindings | `snakebridge/apps/snakebridge/priv/python/snakebridge_channel/` | Bridge `priv/python/snakebridge_channel/` or installed Python package |
| Python observation runner | `snakebridge/tools/snakebridge_observer/priv/python/snakebridge_observe/` | Bridge `priv/python/snakebridge_observe/` |
| Guest distribution recipe | `snakebridge/python/pyproject.toml`, `assemble.py` | Self-contained staged Python source distribution and wheel inputs |

Source/private path resolution is based on actual owning application via module ownership, not hardcoded product app name or repository path. Observer asset lookup is independent of guest asset lookup. Flat projection must preserve these destinations. Semantic compiler identity does not depend on owning application/version. Canonical guest and channel source trees are assembled into Python packaging inputs; Observer and BEAM tooling are excluded.

Next: [Execution paths](03_execution_paths.md).

## Foundation refinement

Generated packages own separate namespaces and use canonical Runtime/Core. Build/native artifact closures are independently selected; current Full Weld outputs remain research-only. See [foundations](../20261219/foundations.md).
