# 05 — Traceability, review gates and closure

**Execution update:** this retains the original remediation scope, stimuli and exit criteria. For the remediated working trees, use [current implementation status](../implementation-status.md) and [current interfaces](../current-interfaces.md) before editing source. Descriptions of original defects are baseline findings, not assertions that the same defects were executed on the remediated code. No test IDs are marked passing.

[Plan index](README.md) · [Acceptance matrix](04-acceptance-matrix.md)

The independent audit classified 10 P0 findings, seven P1 and one P2. This plan retains those IDs for traceability, not as a second normative architecture. Priority here is logical dependency and risk; R numbers are implementation work packages, not new applications or release trains. The user-adjudicated requirements C01–C12 below are architecture IDs; the C01–C09 acceptance IDs in the separate matrix are custody test IDs, not the same namespace (refer to `test Cxx` explicitly).

## All independent audit findings

| Audit ID | Original evidence / risk | Current decision / requirement | Work / acceptance |
|---|---|---|---|
| DCP-01 | Static duplicate Build/tasks/assets, P0 | D-02/13; C12, one Observer | R01/R14; S01/S02/G08/G09 |
| OTP-01 | Static Endpoint restart; reproduced guest re-lease, P0 | D-05/07/15; C01, replacement default + proven reuse | R08/R09; H01–H04/Y07 |
| PY-02 | Reproduced failed arbitrary finalizer replay, P0 | D-07/12; C03, no implicit replay, explicit retry-safe | R07/R08; Y07–Y10/H07 |
| FAIL-01 | Static Pool deadline/proxy race, P0 | D-07/08/15; C02, session retirement + future recovery identities | R09; H05–H08/N06 |
| OTP-02 | Static unbound peer and containment, P0 | D-09; C04 mandatory proof | R10; test C01/C02/C08 |
| OTP-03 | Static record format/write/retirement, P0 | D-09/15; C05 atomic versioned custody + compatible upgrade | R11; test C03–C09 |
| PY-01 | Reproduced ordered dict/kwargs loss, P0 | D-12; C06/C08 lossless supported semantics | R05/R06/R16; Y01/Y02/W01/Q03 |
| PY-03 | Reproduced async generator ordinary handle, P0 | D-12/15; C06 explicit managed activity | R06; Y04 |
| PY-04 | Reproduced reflective cursor bypass, P0 | D-11/12; C06 managed/raw boundary | R06; Y05 |
| FAIL-02 | Static decoder mismatch/descriptor seam, P0 | D-04/07; C08 negotiated compatibility | R05/R14; W01–W08/G07 |
| OTP-04 | Static drain/exclusion and direct authority gaps, P1 | D-05/08/09; C10 | R09/R10/R15; H09/H10/N04/N05 |
| FAIL-03 | Static operation routing and absence ambiguity, P1 | D-06/07; C09 | R04/R09; N01/N02 |
| FAIL-04 | Static identity/cleanup/settlement ambiguity, P1 | D-07/14/15; C02/C03/C09 | R04/R07/R09; N03/N06/H06 |
| BUILD-01 | Static identity and namespace, P1 | D-13; C11 | R12; G01–G03/G06 |
| BUILD-02 | Static manifest claim ambiguity, P1 | D-13; C11 | R12/R14; G04/G05/G08 |
| ENV-01 | Static actual import/approval gap, P1 | D-03/10; C07/C11 | R03/R13; E01–E04 |
| FAIL-05 | Static bounds, diagnostic and span seams, P1 | D-07/11/14; C08/C09/C12 | R04/R05/R15; W03/W08/Q04/Q05 |
| DCP-02 | Static repeated constructors/indexes, P2 | D-01/06; C12 | R02/R04; S03/N03/N05 |
| New owner requirement | Standardized config across both products | D-03; C07 | R02/R03/R13; S03–S06/E01–E03 |

## Architectural requirement coverage

| Architecture C requirement | Implementation owner / packages | Exit proof |
|---|---|---|
| C01 | Guest/Session/Endpoint R08/R09/R10 | Unsafe survives host restart; positive clean handoff / replacement; no unverified reuse |
| C02 | Core/Endpoint/Pool/Runtime R04/R09 | Original owner-correlated handoff or session retirement; no inaccessible committed resource |
| C03 | Guest/Endpoint R07/R08 | Monotonic arbitrary cleanup, bounded qualified retry-safe case |
| C04 | Lifecycle/Binding/Guest R10 | Actual launch-to-peer authenticated relation |
| C05 | Systemd/Lifecycle R11/R15 | Versioned durable identity, atomic publish and positive retirement, compatible upgrade |
| C06 | Bridge Runtime/Guest/Compiler R06/R07/R12/R16 | Ordered lossless supported semantics and differential qualification |
| C07 | Both product configs R02/R03/R13 | Owning defaults, precedence, validation, per-instance isolation |
| C08 | Core/gRPC/Channel R05/R06/R14 | Shared vectors, actual descriptor and live compatibility |
| C09 | Core/Endpoint/Pool R04/R05/R09/R15 | Correct routing, identity, bounded/control progress |
| C10 | Host/Endpoint/Lifecycle R09/R11/R15 | Desired vs transient state, safe drain/update/withdrawal |
| C11 | Compiler/Observer/Env/Runtime R12–R14/R16 | Independent identity/provenance/approval and release artifacts |
| C12 | Observer + existing owners R01/R04/R14/R15 | Unique ownership, subtractive changes, diagnostic policy |

## Review rules for each patch

1. Identify existing owner and exact invariant changed. Prefer local, subtractive changes. Review source dependency direction, public API and state ownership; no scope/handle or job ledger copies, process per resource, additional supervisor or ABI project without actual need.
2. Classify observable contract change vs internal refactor. A new semantic representation or record format needs explicit compatibility decision and positive/negative fixtures; ordinary implementation change doesn't imply version bump. New public config key must have real behavior, default, validation, precedence, documentation and tests. No placeholder or abstract policy hook just for hypothetical use.
3. Attach test results for affected path, including negative/fault case and executed environment. Distinguish static reasoning from native/OS proof. Keep independent artefact versions and provenance. Do not adjust tests to accept silent coercion, unsafe replay or readiness from stale evidence.
4. Review failure semantics across all observers and resource owners: possible dispatch, physical completion, delivery, cleanup, custody, readiness. Check retry behavior, caller ownership, affinity, stale events, late terminal replies, old version records and secret exposure. No permission to weaken guarantee based on default selection.
5. Refresh repo guides, canonical config reference, supported matrix and current evidence inventory when code changes. Preserve prior hashes/logs. Do not edit the normative architecture just to make an incorrect implementation appear conforming; record and adjudicate genuine contract change.

## Definition of done, in order

- **Skeleton corrected:** unique source owners and real native compilation; configuration conventions; shared wire and Python conformance; four reproduced defects now fixed and covered; deterministic native supervision/publication tests; no known P0 architectural violation. Static P1 work corrected and P2 simplification accepted or explicitly justified if unnecessary.
- **Initial runtime qualified:** actual BEAM↔Python supported local/remote/owned paths, Systemd containment-to-peer and crash/recovery evidence, compatible-record update and safe retirement, configured limits/diagnostics, clean handoff/verified replacement where supported. No untested profile presented as supported. A native or Systemd gate blocked by environment is a blocker to its qualification, not a failure of design alone.
- **Release qualified:** actual Weld products and independent wheel/sdist installed by detached consumers, canonical descriptor and supported contract matrix, generated ABI/manifest and environment evidence, no source/path leak, compatible release upgrade/rollback conditions documented. All applicable gates executed and logs preserved.
- **Interop qualified:** representative actual Python library differential matrix with explicit semantics and numerical tolerances, unsupported feature exclusions and reproducible regression fixtures. Expand ongoing coverage as feature work rather than promising universal lossless serialization of all Python objects.

## Deliberate deferrals (not placeholders)

General durable acceptance/recovery ledger, arbitrary external-effect reconciliation and advanced same-incarnation recovery, incompatible-record migration engine, broad mixed-version support beyond tested compatible combinations, distributed BEAM authority, concurrent/async managed profiles, callbacks, bulk/zero-copy/tensor plane, embedded execution and dynamic autoscaling remain conditional. Stable operation/resource identity, proof ownership, record schema/version and negotiated profiles preserve natural extension paths. Implement simple alternatives now when positive evidence suffices (clean handoff, explicitly retry-safe cleanup, ordinary compatible upgrades); do not force elaborate mechanisms into the skeleton or expose no-op options. No unverified recovery or unsafe fallback is an accepted default.

## Next action after this plan

Resume the open work in [implementation status](../implementation-status.md). Establish an approved native toolchain baseline (R00), verify that the consolidated Observer is the sole authored and projected owner (R01), and complete configuration inventory/resolution (R02/R03). In parallel prepare shared wire vectors and deterministic barrier fixtures for R04–R11. Complete the end-to-end vertical slice (explicit config → verified/attached launch → negotiated session → direct and pooled call → scope publication/cleanup → recovery), remaining environment/generation work and exact artifact qualification. Use each gate to merge small validated changes. Once G5 is satisfied, continue the original feature backlog. This edition records existing source corrections but contains no newly passed runtime gates.
