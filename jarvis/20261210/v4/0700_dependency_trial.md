# Recorded dependency results

These observations came from disposable Linux work during architecture design. They explain the selected dependencies. There is no ongoing reproduction task, runner, timing fixture or CI job associated with this record.

| Observed behavior | Result |
|---|---|
| Package solve and compile | Elixir 1.20.5, OTP 29 and SQLite 3.53.4 through Exqlite. The trial dependency lock SHA-256 was `07a0da589c8f71f36e2419498a68bcb4ca9770a2dcd9d92565a50106abffa2c6`. Dependencies emitted compiler warnings. |
| Journal and queue bootstrap | The proposed Ecto schema and Oban migration initialized the same file. The sampled connections reported WAL, foreign keys, synchronous FULL and secure_delete. Integrity checks passed. Twenty structural assertions passed separately on SQLite 3.46.1. |
| Atomic admission of work | A forced error rolled back both domain row and Oban job. A committed transaction ran its Lite worker. |
| Crash rescue | A second VM recovered attempt 1 and completed attempt 2 with one settlement row. A pool connection logged a transient database lock at startup. The product spec initializes the file under the exclusive profile lock. |
| Release composition | Disposable copies of the real desktop Mix project and provider SDK produced both release layouts. The fixed-path build with tz included 51 applications and Jarvis. The generic release included 28 applications and omitted Jarvis. |
| Civil-time queries | The packaged tz library reported IANA 2026d. It distinguished the New York fall fold and spring gap from an ordinary time in Honolulu. |

These results establish Linux feasibility for the specified mechanisms. They do not establish Windows process containment or model accuracy. The owning feature defines the shortest direct assertion for those properties.

## Local model observation on the current workstation

A direct loopback Ollama 0.33.1 call tested the installed text candidate `esc-qwen3:14b-nothink` (model ID prefix `6616a6108144`) under the current WSL environment on an RTX 5060 Ti with 16,311 MiB. It used three short synthetic inputs and a three-field schema at temperature zero. It did not invoke Jarvis, inspect desktop data or exercise the vision route.

| Input | Expected | Observed | Total |
|---|---|---|---|
| Export, read-only dialog, dismiss, Export again | retry, read-only blocker, unknown completion | Correct | 5.64 s including 4.81 s load |
| Export, visibly queued, dialog closes | queued, no blocker, unknown completion | Correct | 0.67 s warm |
| Unidentified control, unknown dialog, repeat click | unresolved action and blocker | Incorrect retry label | 0.68 s warm |

The ambiguity case is a real error. The production validator must require identified repeated actions and independent support before accepting a retry. These three calls measure only the direct text boundary with a small input. The held-out route checks, actual Windows UIA/capture, vision request, pinned Hindsight lifecycle and sustained reference-load measurement remain pending product features. Docker listed no running Hindsight container or matching local image during this check. A Windows PowerShell check found Windows build 26300.0 and Elixir 1.20.5 compiled for OTP 28. That confirms the baseline is installed, while the Windows dependency graph, native features and delivery behavior still need their selected feature checks.

## Outstanding qualification

Hindsight's documented retain identifies a document by a caller-provided ID and replaces it when that ID is reused. The inspected recall contract exposes attribution and tag filters. Contract inspection does not qualify concurrent visibility, safe ranking, deletion propagation or backend capacity ownership. The product acceptance case measures the pinned deployment's append/retrieve/delete behavior and enables concurrent mode only if it passes. The fallback builds append-only segments.

The three direct text calls above remain the only recorded model execution evidence here. The required integrated acceptance covers UIA and pixel branches, held-out semantic accuracy, durable learning, correction, forgetting and reference-load behavior. Results for the integrated Windows slice, local vision, real Hindsight lifecycle and shared-load freshness are pending. The SQLite DDL and diagrams can be checked independently of those capabilities.

## Standalone schema verification

The complete journal DDL executes successfully on SQLite 3.46.1 in a fresh in-memory database with foreign keys enabled. Thirty-nine synthetic SQL assertions passed. They cover missing, cross-task and cross-scope current-task revisions; deferred atomic insertion and safe repointing before deletion; terminal task closure requirements; retention-policy references; origin bounds, selectors and a surviving anchor after raw expiry; ordinary expiration markers and rejection of a forgotten-marker downgrade by update or replacement insert; semantic selection uniqueness, decision references, supersession and retraction; interpretation-unit bounds, exact manifest ordinal and scope, immutable membership metadata, result order and scope, partial settlement and clearing references before expiry; retired-prefix bounds and a synthetic compaction transaction preserving the committed frontier and accepted receipt; input ordering; foreign-key and integrity checks. The canonical encoder fixture also reproduces its stated SHA-256, distinguishes text from binary and gives equal encodings for equivalent object key orders.

These results verify the specified DDL and synthetic SQL operations. They do not implement or qualify the application admission planner, exact primary-member accounting, effective task replay, model/reducer, metadata reclamation policy, protected clock, owner import flow, backup/restore, Windows host, Ecto/Oban integration or Hindsight service. Exercise those behaviors through their deterministic feature cases and separately selected actual dependency and cognitive acceptance cases. No runtime capability is marked accepted by this structural verification alone.
