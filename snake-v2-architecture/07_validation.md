# Validation record and limits of the deliverable

## Observed result

The combined verification run on **28 November 2026** executed the available Python/Node boundaries and static project checks successfully. It did **not** qualify Elixir compilation, Blitz execution, Weld-generated artifacts or a BEAM consumer. The environment contains no `erl`, `elixir` or `mix`; package-host access was blocked, and automatic approval review rejected an escalated Elixir download because sandbox approval is disabled. No alternative downloaded compiler, hand-written Weld output, fabricated lock or success receipt was substituted.

The runner exits **2 for incomplete qualification**, deliberately. Its report contains **4 passed gates, 13 blocked gates and 1 unimplemented production gate**, with no executed gate failures. The exact commands, source hashes and per-gate outcomes are in [`evidence/verification_run/validation.json`](evidence/verification_run/validation.json). Test output is retained beside it. These are reviewable source skeletons with meaningful executed subcontracts; they are not asserted to be compile-qualified or production-ready.

| Boundary | Evidence in this run | Result and limit |
| --- | --- | --- |
| Shared guest value SDK | Python 3.12.14 stdlib unittest; 5 tests including 11 valid and 11 invalid canonical vectors | Passed; proves Python codec/validation cases, not the unrun Elixir decoder side. |
| Bridge guest semantics | Python 3.12.14 stdlib unittest, 15 tests against actual sibling SDK | Passed; includes construction/methods, omission/null/binding, exact handles, atomic allocation, cursor cleanup and nested preflight. |
| Guest × binding independence | Node v24.22.3 and Python; 2 unittest methods spanning Python/JS × framed stdio/loopback TCP | Passed; real child processes/connections and shared fixtures. Not gRPC, production service custody or a BEAM scheduler. |
| Static source boundaries | Python AST and lexical declaration/dependency checks over the actual source trees | Passed; four source Mix files, one direction, no vendored SDK, required package inputs. Not a resolved closure or BEAM xref. |
| Native Snakepit | 25 authored ExUnit cases plus source Mix declarations | Compile/deps/tests blocked by absent Mix. |
| Native SnakeBridge | 6 authored ExUnit cases, including actual generated-module compilation/Docs/export assertions | Compile/deps/tests blocked by absent Mix. |
| Root Blitz orchestration | Explicit root project/task/env configuration against attached guides | Execution blocked. Static correspondence is not a tool run. |
| Weld products | Schema-2 manifests for the real Weld tool, one flat product each | Actual plan/materialization/verification blocked. No generated Weld product is included as if qualified. |
| Both artifacts in downstream BEAM consumer | Actual fixture supplied in `verification/consumer_*` | Blocked; requires real detached Weld paths and Mix. |
| Exact candidate Hex archives | Weld's signed-registry G01–G12 workflow is the specified gate | Not run; candidate versions are unpublished. Path overrides cannot satisfy this gate. |
| Production lifecycle/channel/stream/callback/publication | Explicit unavailable entrypoints and settled semantics | Unimplemented and unqualified; zero claim of production Python execution or OS cleanup. |

The source contains 9 Snakepit Elixir library files and 7 Bridge Elixir library files, with 32 and 12 declared modules respectively (many are data structs/behaviours). These counts describe this baseline, excluding Mix project modules and generated code. They are not a performance result or success criterion. Runtime process boundaries are justified in `01_boundaries.md` and module responsibilities in `09_code_map.md`.

## Tests that changed the design

The independent review found genuine defects in the new code, beyond simply checking the literature. It corrected dialect selection, duplicate-submit reply correlation, owner death during close, scoped byte accounting, physical worker ceilings, diagnostic bounds and stream handle fencing. A private `node/1` helper was renamed to avoid a likely Kernel import conflict. These Elixir changes have source regressions but remain uncompiled.

Python defects were exercised with real red/green witnesses: an iterator's fully wrapped reply exceeded the value budget after provisional handles had already been published; nested invalid handles could be discovered after user hashing; and separate scopes could hold independent tokens for one closeable generator. Final tests now verify atomic full-reply validation, whole-input resource preflight and single-scope cursor ownership. The independent reviewer reran the cursor witnesses. See [`evidence/independent_code_review.md`](evidence/independent_code_review.md).

Three historical introspection observations were also independently reproduced against the supplied Bridge source, matching its audit revision. The third is a helper-level stub-resolution reproduction, not proof of the entire fallback pipeline. New observation helpers address null/binding distinctions; full qualified stub acquisition remains unimplemented. Historical baseline test counts are not included in the new passing totals.

## Verification commands and artifacts

Extract the two source ZIPs and this docset together so `snakepit/`, `snakebridge/` and `design/` are siblings. The evidence runner contains the actual commands and refuses to call a missing tool successful:

```bash
python3 -B design/verification/verify.py \
  --pit snakepit --bridge snakebridge \
  --output verification-runs/review --weld
```

Native source tests and root Blitz tests are independent of detached artifacts. `--weld` executes the installed real tool's setup/plan/full projection/qualification operations. After obtaining **actual** full paths from `mix weld path`, the same runner accepts `--pit-artifact` and `--bridge-artifact` and creates an ordinary independent consumer. It verifies app/module identity, host-owned Runtime behavior and installed private Python assets. Its top-level path override selects one Snakepit artifact; this is explicitly a path-composition test, not Hex installation proof.

For exact unpublished candidate qualification, the supplied Weld guide requires a signed loopback registry named `hexpm`, containing both candidate/dependency archives and the relevant dependency closure, plus its public key. The runner forwards the paired `--registry-url` and `--registry-public-key` options. It does not invent a registry, weaken signature verification or substitute a published unrelated Snakepit version. The current candidate version in both repositories and Bridge's canonical Weld replacement are aligned. [Source: `weld_guides.zip::guides/release_process.md`; `weld_guides.zip::guides/workflow.md`.]

The runner's source inventory binds each source file's SHA-256 to the recorded tests. ZIP inventory/digests are recorded separately in the final delivery check. Tool output can establish only the gate actually run. There is no wall-clock test timing threshold or startup/performance claim.

## Review coverage

The two historical archives contain **160 original files**: 36 in the November 27 audit/critique archive and 124 in the November 28 historical-design archive. Every file has a qualified review record, and every historical record's source hash was checked against the uploaded ZIP member. No historical file or source hash is missing from that coverage. [`evidence/historical_index.md`](evidence/historical_index.md) supplies a per-file interpretation; [`evidence/review_coverage.json`](evidence/review_coverage.json) retains all methods, hashes and exclusions.

The coverage record also includes the supplemental research/addendum, archive map, tool guides, 53 Med Markdown documents, and the latest source repositories' literature/targeted source inspection. It has 1,632 review records for 1,630 unique sources. Those larger counts include mechanical inventory and assisted body review; they are **not** a claim that every production code line was manually audited. Generated duplicates, non-text assets and excluded Git internals are distinguished. Repeated collectors and proposals do not count as independent corroboration.

The source archives establish what was attached. The user's statement establishes that the latest products were published. This work did not download and compare those exact published Hex tarballs, so it does not equate the attached tree's Git identity with published bytes. Current public documentation informed dependency and platform choices; actual chosen dependency resolution remains unrun.
