# Jarvis and Menu Nook Architecture & Implementation Spec (v4)

This directory contains the v4 architecture, contract, and implementation specification (`20261210`) for the paired **Jarvis** and **Menu Nook Desktop** release.

## Overview

The paired product runs **Jarvis** inside the **Menu Nook Desktop** BEAM on Windows:

- **Menu Nook** owns Win32 I/O, native tray/interlock controls (`J4`), source connections, credential/path resolution, and the private Phoenix/LiveView console.
- **Jarvis** owns admission, authorization fencing, the SQLite/FTS5 evidence journal, deterministic context construction, local inference orchestration, working-state reduction, and semantic memory selection.
- **Local inference & memory**: `Inference`/`Ollixir` executes local text and vision requests; **Hindsight** (backed by PostgreSQL) handles optional durable semantic extraction, consolidation, and recall without gating live capture or local working-state updates.
- **Stack & constraints**: Ecto, `ecto_sqlite3`/Exqlite, Oban Lite, Req, `tz`, and `:telemetry`. Ash and Jido are excluded. Builds, tests, installation, and normal operation require zero user-set environment variables.

Reviewed repository baselines referenced across the spec: Jarvis `0a665c6` and Menu Nook `f49a08d`.

## Document Index

### Architecture, Scope, and Outcomes (`0000`–`0500`)

| Document | Title | Summary |
|---|---|---|
| [0000_architecture.md](./0000_architecture.md) | Jarvis and Menu Nook architecture | System overview, runtime flow, core guarantees, established facts, and product scope. |
| [0100_repository_disposition.md](./0100_repository_disposition.md) | Which code the dependencies replace | Disposition of existing Jarvis and Menu Nook codebases and fresh-install replacement strategy. |
| [0200_source_integrations.md](./0200_source_integrations.md) | Source integrations that fit a Windows host | Windows desktop capture, browser, Git/files, editor LSP, Atuin/runners, Polylogue/CASS, Kreuzberg, Singer/Graph, KeePassXC, and grant modes. |
| [0300_context_memory_and_answers.md](./0300_context_memory_and_answers.md) | Continuous cognition and working state | Confidentiality scopes, `work.interpret` packet policy and worked example, multimodal paths, task lifecycle, corrections, and effective-time vs admission-cut replay. |
| [0400_runtime_and_evidence.md](./0400_runtime_and_evidence.md) | OTP runtime, persistence and external process contracts | Process ownership, Windows Job Object boundaries, durable record families, 7-step admission-to-backup flow, and cross-boundary invariants. |
| [0500_delivery_and_qualification.md](./0500_delivery_and_qualification.md) | Delivery outcomes and owner questions | Feature milestones, benchmark owner questions, and delivery gates from P0 onward. |

### Implementation Map, Contracts, and Design (`0600`–`0690`)

| Document | Title | Summary |
|---|---|---|
| [0600_jarvis_composition_and_disposition.md](./0600_jarvis_composition_and_disposition.md) | Jarvis implementation map | Internal dependency direction (`contracts`, `core`, `cognition`, `runtime`), module-by-module disposition, and cognitive behaviors to preserve. |
| [0610_functional_core_and_interfaces.md](./0610_functional_core_and_interfaces.md) | Public interfaces and the functional core | Facade API, error codes, boundary data types, canonical encoder, pure decision functions, behaviours (`SourceAdapter`, `HostServices`, `Completion`, `SemanticProjection`), and commands/queries. |
| [0620_nook_host_and_native_shell.md](./0620_nook_host_and_native_shell.md) | Menu Nook Desktop and Win32 implementation | Nook file assignments, `J4` control pipe and pairing protocol, Win32/UIA/WGC observation envelope, VS Code LSP relay, helper CLI transport, and capture safety. |
| [0630_source_adapter_contracts.md](./0630_source_adapter_contracts.md) | Implementing the source sessions | Per-source checkpointing and fixtures, `desktop.*` envelope, backpressure, canonical origins, and post-expiry/post-restore reconciliation (`retired_prefix`, `restore_uncertain`). |
| [0640_supervision_and_state_machines.md](./0640_supervision_and_state_machines.md) | Supervision, live ownership and state transitions | OTP supervision tree, startup/failure policies, lifecycle state machines, concurrency fencing, shutdown order, and clock/expiry ownership. |
| [0650_sqlite_schema_and_transactions.md](./0650_sqlite_schema_and_transactions.md) | SQLite journal | Complete `STRICT` SQLite DDL, triggers, FTS5 table, `interpretation_unit` accounting, `task_revision` replay, `evidence_origin`/`origin_block`, transaction rules, and metadata compaction. |
| [0660_pipeline_workloads_and_effects.md](./0660_pipeline_workloads_and_effects.md) | Jarvis-owned pipeline and product behaviors | Work registry and subtypes, 6-step continuous pipeline, proposal reduction, slot arbitration, multi-step research, Hindsight adapter (OpenAPI `1.3.2`), local completion contract, and failure diagnosis. |
| [0670_profile_creation_and_recovery.md](./0670_profile_creation_and_recovery.md) | Profile creation, forgetting, backup and recovery | Storage layout, external guard directory, 5-step restrictive change journal, retention classes, short-lived raw vs durable anchors, monotonic UTC floor, backup/restore, and metadata budgets. |
| [0680_build_configuration_and_implementation.md](./0680_build_configuration_and_implementation.md) | Build, configuration and implementation order | Pinned dependency baseline, capacity sizing, Repo/Oban bootstrap settings, chunked large-input transfer, bootstrap JSON format, P0–P7 work packages, and Hindsight deployment settings. |
| [0690_qualification_and_review.md](./0690_qualification_and_review.md) | Feature assertions and design review | Minimal admission transcript, fast vs exceptional test matrix, selected `:live`/`:slow` capability checks, and contract/coverage/intelligence regression criteria. |

### Trials, Catalogue, Configuration, Testing, and Telemetry (`0700`–`0740`)

| Document | Title | Summary |
|---|---|---|
| [0700_dependency_trial.md](./0700_dependency_trial.md) | Recorded dependency results | Linux dependency/Oban trial observations, initial WSL `esc-qwen3:14b-nothink` probe, SQLite `3.46.1` DDL verification, and pending Windows/Hindsight qualifications. |
| [0710_contract_catalogue.md](./0710_contract_catalogue.md) | Contract catalogue for the paired desktop release | Host/actor/source capability establishment, canonical digest formulas and test vector, full command/query tables, and HTTP/wire validation rules. |
| [0720_configuration_and_entry_points.md](./0720_configuration_and_entry_points.md) | Configuration and entry points | Zero-env-var contract, `build.ps1`/`install.ps1`/Mix workflows, `:host` vs `:generic` Mix target switching, removal of ambient env lookups, and long-running owner settings. |
| [0730_async_feature_testing.md](./0730_async_feature_testing.md) | Fast, isolated feature tests | `async: true` ExUnit standards, `:live`/`:slow` exclusion, manual clocks/timers, per-test dynamic Repo/Oban isolation, behaviour fakes, and deterministic synchronization rules. |
| [0740_instrumentation_and_debugging.md](./0740_instrumentation_and_debugging.md) | Instrumentation and debugging contract | `:telemetry` event taxonomy, trace/span correlation, 1,024-entry bounded ETS diagnostic ring, privacy/redaction rules, and first-failure diagnosis tables. |

### Visual Architecture Views (`0800`–`0840`)

| Document | Title | Summary |
|---|---|---|
| [0800_system_and_build_views.md](./0800_system_and_build_views.md) | System and build views | Diagrams of the single-BEAM runtime, repository staging/release assembly, and latest-head vs pending-unit coverage. |
| [0810_interfaces_and_functional_core_views.md](./0810_interfaces_and_functional_core_views.md) | Interfaces and the functional core | Diagrams of retained vs live-only acquisition lanes and pure core context/task/coverage reduction. |
| [0820_otp_and_lifecycle_views.md](./0820_otp_and_lifecycle_views.md) | OTP ownership and working-state lifecycle | Diagrams of supervisor ownership, working-state transitions (`Empty` to `Current`/`LastKnown`), unit dispositions, and clock floor updates. |
| [0830_evidence_and_pipeline_views.md](./0830_evidence_and_pipeline_views.md) | Evidence, continuous cognition and memory | Sequence flow from admission to Hindsight projection, raw vs durable-anchor lineage, and partial-coverage settlement. |
| [0840_answers_actions_and_recovery_views.md](./0840_answers_actions_and_recovery_views.md) | Answers, actions and recovery | Diagrams of question/resumption synthesis, forgetting/expiry/backup restore, and post-restore forward boundary vs uncertain overlap handling. |

## Reading Paths

- **First-time orientation**: Start with [0000](./0000_architecture.md), scan the diagrams in [0800](./0800_system_and_build_views.md)–[0840](./0840_answers_actions_and_recovery_views.md), then read [0500](./0500_delivery_and_qualification.md) and [0680](./0680_build_configuration_and_implementation.md) (P0–P7 packages).
- **Jarvis core, schema, and runtime**: Read [0600](./0600_jarvis_composition_and_disposition.md), [0610](./0610_functional_core_and_interfaces.md), [0640](./0640_supervision_and_state_machines.md), [0650](./0650_sqlite_schema_and_transactions.md), [0670](./0670_profile_creation_and_recovery.md), and [0710](./0710_contract_catalogue.md).
- **Menu Nook host, Win32 shell, and source adapters**: Read [0100](./0100_repository_disposition.md), [0200](./0200_source_integrations.md), [0620](./0620_nook_host_and_native_shell.md), and [0630](./0630_source_adapter_contracts.md).
- **Cognition, answers, and Hindsight memory**: Read [0300](./0300_context_memory_and_answers.md) and [0660](./0660_pipeline_workloads_and_effects.md).
- **Build, testing, and telemetry**: Read [0700](./0700_dependency_trial.md), [0720](./0720_configuration_and_entry_points.md), [0730](./0730_async_feature_testing.md), [0740](./0740_instrumentation_and_debugging.md), and [0690](./0690_qualification_and_review.md).

## Current Baseline & Implementation Order

Per [0680](./0680_build_configuration_and_implementation.md) and [0700](./0700_dependency_trial.md), package resolution, SQLite DDL execution, and Oban Lite crash-rescue mechanics were verified on Linux (`Elixir 1.20.5` / `OTP 29` / `SQLite 3.53.4` and `3.46.1`), while the paired Windows desktop target (`OTP 28`), native UIA/WGC capture, vision route (`qwen2.5vl:7b`), Hindsight lifecycle, and sustained capacity checks are gated across packages **P0–P7**, starting with **P0** (paired build and desktop cognitive feasibility slice).
