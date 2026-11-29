# 02 — Source graph and Weld composition

**Reading guide:** functional and state diagrams specify target contracts; the source alignment note identifies the current implementation subset and proof limits.

[Architecture index](../README.md) · [Decision record](../decisions.md)

The source graph is an enforced architectural boundary. Dependency arrows below point **from dependent to dependency**. They are not call-flow arrows. Product composition, process topology and public distribution identity are separate decisions.

## 1. Exact final component layout

```text
snakepit/
  mix.exs                                      tooling root (existing)
  core/
    snakepit_core/mix.exs                      existing
    snakepit_worker/mix.exs                    existing
    snakepit_pool/mix.exs                      existing
    snakepit/mix.exs                           existing
  extensions/
    snakepit_grpc/mix.exs                       existing

snakebridge/
  mix.exs                                      tooling root (existing)
  core/
    snakebridge_runtime/mix.exs                existing
    snakebridge_compiler/mix.exs               existing
  tools/
    snakebridge_env/mix.exs                    new
    snakebridge_observer/mix.exs               new
  apps/
    snakebridge/mix.exs                        existing
  integration/
    consumer/mix.exs                           fixture (existing)
    runtime/mix.exs                            fixture (existing)
  python/
    pyproject.toml                             Python distribution recipe (new)
    assemble.py                                assembly tooling (new)
```

| Count | Pit | Bridge | Total |
| --- | ---: | ---: | ---: |
| Product component projects | 5 | 5 | 10 |
| Tooling roots | 1 | 1 | 2 |
| Integration fixture projects | 0 | 2 | 2 |
| Mix files | 6 | 8 | 14 |
| Published Hex products (selected design) | 1 | 1 | 2 |

## 2. Source dependency graph

```mermaid
flowchart TD
    subgraph Pit[Snakepit]
        SP[snakepit composition] --> CORE[snakepit_core]
        SP --> W[snakepit_worker]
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
        SB --> CP[snakebridge_compiler]
        SB --> EN[snakebridge_env]
        SB --> OB[snakebridge_observer]
        OB --> EN
        OB --> CP
    end
    RT --> CORE
```

Core, Worker and Pool have no third-party dependencies (Worker/Pool depend on Core). Compiler and Env are independent of other product components. Observer has no Pit or Runtime edge. Runtime does not import Worker, Pool, gRPC, Env or Compiler. The composition can call a standard Pit executor if the host explicitly includes it; this is not a new transitive source dependency. The emitter prints a public Runtime API call as source text; it does not compile against that API. Binding ABI and environment approvals are data boundaries, not reasons for another Mix project.

## 3. Why the two additional components earn their cost

| Component | Dependency boundary |
| --- | --- |
| `snakebridge_env` | Resolve and plan a Python environment or approve compatibility without starting workers, importing Compiler, or loading Runtime. |
| `snakebridge_observer` | Effectful acquisition and build tooling depend on Env and pure Compiler only. Move `SnakeBridge.Build` directly, without a forwarding facade. |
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

The authored Runtime `mix.exs` has a fixed dependency `{:snakepit_core, path: "../../../snakepit/core/snakepit_core"}`. Bridge `scripts/prepare_publication.py` creates a new content-addressed stage beneath `.publication/`, substitutes exactly that declaration with `{:snakepit, "~> 1.0.0"}`, and checks authored staged files on reuse. The authored checkout remains unchanged. The root wrapper invokes actual Weld with the staged root. This is an explicit source adaptation, not an unsupported manifest key, app alias, environment selector or `MIX_ENV`-based product switch. The staging mechanism was exercised on an earlier source snapshot; actual Weld/native projection is not qualified for the remediated repositories.

The two actual flat manifests select `core/snakepit` and `apps/snakebridge`. Private component closures flatten to their respective product. Blitz/Weld remain tooling-only. Both projection guards include the two new private applications in the exclusion list. Detached consumers must observe public app identities only, correct asset ownership, one copy of neutral modules, and ordinary public version constraints. No artifact is claimed published.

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

### Post-remediation source and projection status

Observer now owns the sole `SnakeBridge.Build`, generation task and observer Python assets. The duplicate app copies were removed. The existing graph and public package adaptation remain normative; do not reintroduce a Runtime/Pit dependency for Observer or add another Hex package for the guest ABI. The independent guest assembly now checks the canonical descriptor; it is not an extra Mix project. Actual Weld projections, signed registry consumers and installed Python artifact remain unqualified. See [R01/R14](../remediation-plan/README.md) and [current interfaces](../current-interfaces.md#1-source-ownership-and-distribution).
