# Falsification and representative flows

Historical findings are not blanket verdicts. The Snakepit audit is chiefly static evidence with explicit runtime limitations; the Bridge audit includes executed Python reproductions but no live BEAM/pool proof. This design preserves those evidence classes. A proposed test, an old passing test and a new executed test have different force.

## Snakepit: all F01–F19

Source register: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/06-findings.md`. Proposed historical oracles: `snake20261127.zip::snakepit_bridge_slop_report/snakepit/07-assurance.md`.

| Findings | What would falsify this design | Current architectural test / remaining boundary |
| --- | --- | --- |
| F01 | Custodian loss leaves old ready capacity or deletes neighboring instance; cohort reset preserves a supposedly lost scope | `runtime_test.exs` declares pool reset/peer survival; real durable custodian/OS restart unimplemented. The original preference for preserving workers is deliberately replaced by coherent invalidation. |
| F02–F03 | Failed observation/signal or recycled identity removes debt; one reservation cleanup affects another launch | Model quarantines until exact `gone`; actual service receipt, descendant and crash-window tests required. |
| F04 | Concurrent first calls bind one strict scope to two workers or queue wakeup silently rebinds | `model_test.exs`: first-binding race and eligible queue; unrun Elixir. |
| F05–F06 | Start/task failure strands caller, double-settles, runs unsupervised or retries uncertain effect | Model dispatch/retire semantics; real task/effect integration closed. |
| F07–F08 | Stale ready/DOWN/receipt changes replacement load or releases twice | Exact route/attempt tests including `gone` before DOWN, duplicate submission and late completion; real channel integration closed. |
| F09 | Profile advertises two slots but guest is serial or blocks its control path | Initial profile requires exactly one; real gRPC execution/control responsiveness gate unrun. |
| F10 | Unauthenticated/oversized/unsupported input reaches guest/unsafe decoder | Canonical value corpus/probes executed; real private endpoint/credential/protobuf limits gate unimplemented. |
| F11 | Delayed timer lets expired queued work dispatch, resets budget or reports late success | `model_test.exs` delayed wakeup/deadline race; finite facade wait implemented but unrun; coordinator timer and guest budget propagation unimplemented. |
| F12 | Spawn window produces ownerless process; stale cleanup kills replacement | Typed launch intent/receipt, journal and service-manager protocol; no OS proof in current tests. |
| F13 | Scope close clears record before exact cleanup or old callbacks/refs survive reincarnation | Model close/owner-DOWN/fenced ack; guest exact-scope tests executed; external close route closed. |
| F14–F15 | Blocked stream frees slot, error becomes synthetic success or modes schedule differently | Pure stream and shared model tests declared; actual push stream/callback effects unavailable. |
| F16–F17 | Killing actual owner harms peer pool, loses outcome or leaks guest while test only checks synthetic tree | Real skeleton OTP restart tests declared but unrun; actual guest lifecycle not claimed. |
| F18–F19 | Detached artifact needs checkout-only file, wrong ABI marked ready, startup mutates environment | Explicit app `priv`, Weld input contract, downstream fixture and environment handshake; all Mix/Weld/installed gates blocked. |

## SnakeBridge: all 41 findings

Source register: `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/06-findings.md`. Historical runs: `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/10-execution.md` and `snake20261127.zip::snakepit_bridge_slop_report/snakebridge/evidence/reproduction-output.txt`.

| Findings | Required negative control / counterexample | Current evidence boundary |
| --- | --- | --- |
| R-01, R-05 | Restart/first binding/reference use chooses wrong owner | Host/model ExUnit declared; no BEAM execution. |
| R-02, R-03, R-04 | Forgotten close debt, optional-module probes, forever-growing decoded-ref owner inventory | No Bridge manager/probe path; model owns close; guest table bounded. |
| R-06, R-07 | Prefix deletes another scope; cap evicts existing or partially returns new handles | Python exact-scope and atomic conversion tests executed. |
| R-08, R-09 | User tag-like maps interpreted as refs; unresolved nested refs used as hash keys | Shared codec + Python materialization/preflight tests executed. |
| R-10 | Exhaustion/error/partial use leaks or prematurely closes cursor | Python next/close/finalizer tests; explicit pull API; no automatic Enumerable claim. |
| R-11, R-12, R-13 | Unsupervised stream, wrong callback route, unbounded/reentrant host work | Typed stream/callback semantics; external paths unavailable. |
| R-14 | First lookup starts an unowned registry | Immutable compiler plan; no lazy runtime registry. |
| B-01, B-02, B-03 | Stale fast path, stale lock takeover or mixed generation reader | Publication unavailable; immutable-generation design settled; actual multi-process publication gate not run. |
| B-04, B-05 | Prefix/path/name collision or verifier checks existence only | Plan alias/module checks; full output-tree digest/path gate is publication obligation. |
| B-06, B-07 | Package/ABI change not invalidated; observation mutates global env | Explicit identity and separate observer runner; complete environment gate unimplemented. |
| I-01, I-02, I-03 | `None` lost; descriptor self stripping; wrong qualified stub | I-01/I-02/I-03 helper historically reproduced again; new Python null/binding regressions executed. Full stub fallback unimplemented, no I-03 closure claim. |
| I-04, I-05, I-06 | Fabricated longest overload, unbounded scan, nondeterministic default repr | Typed alternative signatures, bounded explicit selection, knowledge states; broad inference/acquisition deferred. |
| G-01, G-02, G-03 | Argument/control ambiguity, manifest arity drift, name/path collisions | Uniform /3 and one plan; compiled export test declared, not run. |
| G-04, G-05, G-06 | Wrong constructor shape, lost legal kwargs, escaped-doc corruption, duplicate generators | Python constructor/dynamic tests; one frontend emission path; compiled Docs test unrun. |
| D-01, D-02, D-03, D-04 | Divergent schema/codecs, dishonest types/docs or unsupported compatibility claims | Shared SDK/IR, conservative unknowns, explicit greenfield API; no full compatibility promise. |
| E-01, E-02, E-03, T-01 | Defaults hide bad config; unknown operation falls through; unqualified package; test lacks observable | Negative value/dialect/opcode/provenance probes; real package qualification blocked. |

## Representative end-to-end compositions

**Copied call.** Consumer constructs a Context and calls dynamic or generated Bridge API. The common lowering produces a Python operation; Pit validates deadline/capability/size and selects an exact ready incarnation. A committed dispatch yields one attempt. The guest validates envelope and all nested resources, invokes Python, validates the full result and sends one terminal. The coordinator releases only that lease and returns a completed outcome. In the skeleton, lowering/guest conversion/protocol probes run independently; the public runtime stops before foreign effect with `not_implemented`. The unconnected production path is explicit.

**Stateful constructor and method.** Creator opens a strict scope, constructor admission binds it, guest allocates a handle transactionally. Later method uses that same scope and route; a stale or cross-scope nested handle is rejected before descriptor/import/hash effects. Release invalidates aliases of that token. Guest tests exercise actual constructor/method/release. Runtime model tests declare exact binding and nested fence checks. No guest table in Bridge's BEAM facade shadows this state.

**Deadline versus completion.** A request is dispatched, the caller's deadline passes, then a success arrives. Expiration precedes handling of the event. Caller receives unknown, worker is irreversibly retiring, and its bound scopes are lost. Late success changes nothing. An exact absence receipt removes the old physical slot; only then can a fresh generation be provisioned. A stale old cleanup/ready/terminal cannot affect it. Model tests declare this full causal sequence.

**Close versus owner death.** Explicit close marks a scope closing while its accepted request drains. If owner death occurs during that drain, the active generation retires immediately. Merely noting that it was already closing must not skip the owner-death transition. This defect was found in independent review and corrected in the model with a dedicated regression. Real monitor/cohort tests remain unrun.

**Cursor response under pressure.** A generator produces an item containing a new opaque object near the item budget. Wrapping the item in its actual next receipt exceeds the canonical value limit. No handle may be published, and cursor finalization/cleanup must be observable. A second scope cannot hold another token for the same live cursor and be disrupted when the first closes. Both cases were reproduced against new Python code and corrected with regressions.

**Consumer composition.** Extract both source repos as siblings, build native projects independently, obtain real Weld full artifacts, then compile a detached consumer depending on both artifacts. Verify disjoint owned module sets, one shared contract, no implicit pool at application start, host-owned Runtime and installed Python asset imports. Path-consumer success is a different gate from exact Hex archive resolution through Weld's signed candidate registry. Neither gate was executed here because Mix is absent.

## What the 2×2 probes establish

Both Python and JavaScript guests execute the same `probe/1` operations over a length-framed stdio process and a length-framed loopback TCP connection. The test changes guest language and communication binding independently, rather than calling two serializers the same transport. It exercises canonical copied values, large integers, completed guest failure, unsupported version, live objects, capacity rejection, full route/scope fencing, release, restart and oversized-header rejection. Test guests are excluded from the Hex package.

These tests establish only those real process/communication facts. Killing and waiting for their direct child proves that child was reaped, not that a production descendant tree, systemd cgroup, BEAM scheduler or gRPC stream was qualified. The test oracle does not substitute for production effects. The exact command/results are in `07_validation.md` and the machine-readable report.
