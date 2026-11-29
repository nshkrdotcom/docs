# 04 — Acceptance matrix

**Execution update:** this retains the original remediation scope, stimuli and exit criteria. For the remediated working trees, use [current implementation status](../implementation-status.md) and [current interfaces](../current-interfaces.md) before editing source. Descriptions of original defects are baseline findings, not assertions that the same defects were executed on the remediated code. No test IDs are marked passing.

[Plan index](README.md) · [Traceability and exit](05-traceability-and-exit.md)

**Status: specified, not executed in this documentation revision.** B00/B01 refer to prior observations only; run them again before claiming current branch results. For each test record exact code revision, artifact/toolchain/environment, fixture/seed, assertion, execution command, outcome, logs and residual exclusions. A native fake establishes state transition logic, not proof of actual OS/transport behavior. Use deterministic barrier messages for races; actual guest and Systemd integration follow. No random sleeps as the only synchronization.

## B — Baseline

| ID | Stimulus / surface | Required result | Work |
|---|---|---|---|
| B00 | Validate ZIP SHA/CRC and source inventory, inspect repo graph | Exact current baseline and diff; no inventory refresh hiding changed files | R00 |
| B01 | Toolchain checks, both native `check.sh`, B Python/schema/runtime, baseline probe | Capture prerequisite vs test failures separately; reproduce defects before fixing where possible | R00 |

## S — Source and config

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| S01 | Isolated Observer plus combined roots | One Build, task pair and Python observer package; correct defining source/import location | R01 |
| S02 | Deliberately duplicated module/task/package/projected path fixture | Existing boundary guard rejects collision; no dependency closure change | R01 |
| S03 | Audit every option/default and direct leaf/composition resolver | One owner for same setting, documented precedence/units; same semantic config | R02/R03 |
| S04 | Absent/nil/false, explicit override, invalid type/range, duplicate/unknown key, nested collections | Deterministic validation, no silent merging or fallback; fail before effects | R03 |
| S05 | Two isolated runtime topologies/configs and standalone Python launch | Independent resolved policy, no hidden global reads; actual negotiated limits respected | R03 |
| S06 | Invalid topology/store alias, unsupported mode, secret-bearing inputs/status | Fail closed before launch; no nonfunctional config options, redacted diagnostics | R03 |

## N — Neutral contract and routing (native Core/Worker/Pool tests)

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| N01 | A lacks operation, B supports; stale A eligibility | Select structurally suitable B or proven non-dispatch bounded reselection; Endpoint final check | R04/R09 |
| N02 | Unsupported/missing capability, invalid request, observation-less explicit local binding | Strict remote fails closed; local narrower contract explicit; invalid request no bouncing | R04 |
| N03 | Rejected candidate then second target, late mismatched frame | Correlated logical/semantic identity, separate selection span, stale terminal never settles | R04 |
| N04 | Scoped close under exclude/drain and incompatible ordinary deployment requirement | Original cleanup route preserved; scope/fence/auth still enforced; no migration | R04/R09 |
| N05 | Subscriber/source restarts, old token/sequence, Pool queue saturation | Derived observation invalidated, bounded resubscribe; no busy broadcasts or guessed physical capacity; reservations consistent | R04/R09 |
| N06 | Completed semantic error with cleanup failure, unknown create with no token, minimal fallback terminal | Physical result, delivery, cleanup distinct; known obligation counts not heap census; no fabricated rejection | R04/R09 |

## W — Wire / interoperability contract

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| W01 | Shared positive value vectors, reserved tag escape, bytes/text, typed extension, neutral map | Both languages normalize identical specified semantics; canonical bytes only where contractual | R05/R06 |
| W02 | Extra fields on authority-bearing tags, duplicate JSON fields, malformed handle/scope/outcome | Symmetric reject with bounded safe error; no extra field discarded silently | R05 |
| W03 | Huge decimal, structural uint/budget limits, deep nesting, bad base64, float special cases | Bounded conversion, exact supported values, explicit unsupported/rejected domain | R05/R06 |
| W04 | Wrong session/incarnation/worker/attempt/epoch, malformed terminal after dispatch | Never accepted; unknown if possible dispatch; no replay | R05/R09 |
| W05 | Terminal frame oversized after user effect; cursor/handle staged output | Minimal completed error if encodable else unknown; no leaked published resource, no rejected effect | R05/R06 |
| W06 | Matching proto but incompatible body/semantic/capability/ABI | Negotiation before ready rejects; no permissive decoder fallback | R05/R14 |
| W07 | Actual independently deployed compatible release combinations | Match supported contract, pass positive/negative live calls; incompatible combinations explicit fail | R05/R14 |
| W08 | Ingress saturation, renewal/close concurrent with long serial call, bounded decode | Qualified control progress and bounds; lease expiry not proof of destruction | R05/R15 |

## Y — Python semantics and cleanup (guest + live channel + native paths)

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| Y01 | `{'z':1,'a':2}` both directions, ordered keyword pair input and dynamic/generated calls | Python observable iteration/kwargs order preserved; unordered Elixir map explicitly different convenience | R06 |
| Y02 | Omission vs None, repeated kw name, key types/equality, tuple/list, bytes/text, exact bounded integer | Exact supported semantics and duplicate/unsupported rejection; not stringification | R06 |
| Y03 | Copy/strict copy/ref, cyclic graph, alias and materialization, scoped receiver | Declared identity/alias policy; no silent loss or unauthorized export; materialize not release | R06 |
| Y04 | Native coroutine, Future, async generator/iterator direct/nested, sync returns activity | Completed unsupported managed activity error; safe known owned disposal only, no guessed cancellation | R06 |
| Y05 | Managed cursor `next` produces cyclic/oversized item; exhaustion/error; raw `__next__`/passed as argument | Invalidate after unpublishable advance; managed bypass denied or explicit irrevocable raw escape; aliases fenced | R06 |
| Y06 | Constrained reflection bypass; adapter prepare effects then error | Guest authorization before lookup; effectful path cannot report proven non-dispatch | R06 |
| Y07 | Arbitrary finalizer increments then raises; repeated explicit close/lease sweep; Hello | Exactly one managed invocation by default; failure retained; no unverified re-lease | R07/R08 |
| Y08 | Explicit applicable retry-safe operation fails then succeeds | Bounded declared retry, no overlap, historical failure recorded and resolution explicit; arbitrary policy unchanged | R07 |
| Y09 | Finalizer lookup raises, BaseException, hang, mixed release, exhausted cursor close fails | Revocation before effect, partial/unresolved truth, primary error preserved, no fabricated success | R07 |
| Y10 | Healthy pre-dispatch close rejection; confirmed close; actual containment destroyed | Live route kept only in first case; logical vs physical proof distinct; no assertion of external effects undone | R07/R11 |

## H — OTP, publication and lifecycle races

| ID | Deterministic stimulus | Required result | Work |
|---|---|---|---|
| H01 | Kill Endpoint before/after dispatch, guest survives; terminal send lost | New local epoch but unsafe old incarnation unavailable; no inferred old completion or replay; positively verified replacement admitted | R08/R09 |
| H02 | Registry/Children/Session/Pool restart separately; stale fenced event | Correct dependent restarts, symbolic references re-resolve, no fabricated old scopes; healthy unrelated workers preserved | R08/R09 |
| H03 | Healthy controlled drain, finish cleanup and authorized handoff; attempt with unresolved obligation | Proven clean same-incarnation reuse under new session/epoch succeeds; unresolved case refuses; old tokens invalid | R08/R09 |
| H04 | Lease expiry, lost cleanup response, provider custody loss, then attempted reconnect | No safety reset; no unilateral reclaim on custody loss; positive recovery proof required | R08/R10 |
| H05 | Scope guest commit barrier, proxy/Pool killed, original owner C alive | Session retired if handoff unresolved; no inaccessible live scope; no generic ledger | R09 |
| H06 | Deadline before submission, after dispatch, after Endpoint install, before/after consumer receipt | Only proven non-dispatch rejected; outer unknown distinct from known physical; handoff/retire correct and one caller response | R09 |
| H07 | Owner dies during scoped work/cleanup, finalizer failure | Original affinity cleanup, ownerless obligation retained; unsafe incarnation not reused | R07/R09 |
| H08 | Direct and pooled scoped handle export delivery loss; late matching terminal | Publication protection same as open scope; late completion recorded, no token revival or replay | R09 |
| H09 | Drain/exclude, Pool/Endpoint restart, desired persistent withdrawal | Volatile actions reset only as documented; desired withdrawal reapplied before admission; cleanup path intact | R09 |
| H10 | Planned retirement vs abrupt provider loss during active work | Withdraw first when planned; involuntary uncertainty explicit; no independent lifecycle bypass | R09/R10 |

## C — Custody and record compatibility (real isolated Systemd / filesystem)

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| C01 | Launch A, connect B with same logical ID/shared credential | Wrong peer refused; exact authenticated server proof tied to actual contained launch | R10 |
| C02 | Correct peer, rotate launch proof, stale peer after replacement | Ready only after correct proof; reclaim identity matches executing incarnation; no stale acceptance | R10 |
| C03 | Crash at temp write/sync/publish/directory sync before launch | Complete durable record before launch or no launch; no unsafe deletion of uncertain final record | R11 |
| C04 | Lose accepted manager launch reply, delayed job, missing receipt | Reconcile original intent; no overlapping launch until positive absence/no pending job | R11 |
| C05 | Restart BEAM/manager, remove desired worker, change current naming/options | Declared store still reconciles recorded original identity; retain unresolved record | R11 |
| C06 | Repeated positively reclaimed intents exceeding active record bound | Safe retirement keeps store usable; unresolved entries not evicted | R11 |
| C07 | Corrupt/unknown record, permissions/symlink/alias, authority lost | Preserve record; fail closed unsafe mutation; read-only diagnostics, no blind kills | R11 |
| C08 | Old supported record read by compatible newer host; planned update with valid custody | Original identity and reader contract preserved; no forced hard reset for mere release change | R10/R11/R15 |
| C09 | Exclusive custody transfer vs concurrent old/new controllers; incompatible format | Never concurrent authority; incompatible record remains intact; migration only explicit qualified case | R11/R15 |

## G — Generation and independent artifacts

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| G01 | Golden canonical Plan/input digest in clean roots and supported toolchains | Stable expected identity where promised; path-independent semantics; digest computed once | R12 |
| G02 | Reorder unordered set vs ordered inputs; change semantic facts/provenance | Correct identity changes; distinguish structural compatibility from artifact/provenance changes | R12 |
| G03 | Host namespace, cross-generation export/path, metadata/framework collision | Rejected before write; Compiler remains pure | R12 |
| G04 | Forged Plan, partial output, modified manifest/hash, unexpected file/path traversal | Validation/integrity checks fail safely; no unsafe write | R12 |
| G05 | Tamper with bytes and matching manifest, expected trusted digest, independent replan | Integrity ≠ origin; explicit expected artifact and reproducibility verdicts distinguished | R12 |
| G06 | Native generated exports, dynamic calls, old compatible descriptor vs unsupported ABI | Correct semantic ABI/receiver/ordered kwargs; reject unsupported before dispatch | R12 |
| G07 | Mismatched canonical proto and generated stubs | Assembly rejects actual descriptor mismatch | R14 |
| G08 | Real flat Weld projection, exact path/Hex consumer | Two public apps, one Observer, no private/source dependency leaks or duplicated assets | R14 |
| G09 | Wheel/sdist build and install in clean Python | Intended guest entry point/imports; no Observer, independent artifacts | R14 |
| G10 | Independently released supported combinations and rollback order | Tested compatibility matrix with actual package hashes and known exclusions | R14 |

## E — Environment and approval

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| E01 | Missing interpreter, desired lock but wrong installed libs, alternative approved environment | No implicit fallback/install; evidence distinct from intent; host policy explicit | R13 |
| E02 | Ambient cwd/PYTHONPATH/PYTHONHOME shadow, direct Resolution, duplicate environment keys | Intended actual module loads or reject; legitimate child-only workload vars remain | R13 |
| E03 | Old Context approval, new fence/environment, policy withdrawal, missing approval | Snapshot semantics explicit; stale/mismatched required approval rejects; structural-only not certification | R13 |
| E04 | Failed observation import/native descriptor, bounded output/time | Accurate provenance/availability, no implicit compile-time observation; no containment overclaim | R13 |

## Q — Integrated qualification

| ID | Stimulus | Required result | Work |
|---|---|---|---|
| Q01 | Actual local + remote TLS attached and owned public vertical slices | Runtime API through real BEAM→Python in each supported profile; correct distinct ownership | R14/R15 |
| Q02 | Planned compatible rolling member update with other worker serving | Scoped cleanup route, re-admit after verified readiness; failure/rollback explicit, no transparent migration claim | R14/R15 |
| Q03 | Same library case native Python vs dynamic/generated BEAM | Exact discrete comparison, justified numerical tolerances, type/shape/identity/error semantics | R16 |
| Q04 | Status/crash/Telemetry and constrained exception carries fixture secret | No secret or raw payload leak; stable approved error, opt-in bounded trusted debug | R04/R15 |
| Q05 | Reused Context, reselection, internal cleanup, slow telemetry callback/load | Fresh causal spans and honest bounds; no authority through telemetry; documented integration risk | R04/R15 |
| Q06 | Seeded property/fuzz value, kwargs, error and cursor cases | Minimized failures retained; no hidden coercion or silent skips | R16 |
| Q07 | NumPy/SciPy/tabular/ML/general libraries selected matrix | Explicit support by feature/version/profile; exact vs tolerance vs unsupported differentiated | R16 |
| Q08 | Repeated resource/iterator/model workloads and recovery under measured load | Bounded actual ownership/cleanup and qualified performance envelope; no leak assertions without proof | R16 |
| Q09 | Extended artifact/version/environment tests | Published reproducible matrix, unsupported/skip reasons, no unqualified universal claim | R16 |

## Existing execution surfaces

Run component-native `mix test`, both `scripts/check.sh` and boundary/projection checks. B scripts: `scripts/check_python.sh` (also native prerequisite), `scripts/check_schema.sh ../snakepit`, `scripts/check_runtime.sh`, `scripts/check_runtime.sh --offline`, `scripts/check_runtime.sh --remote --config /absolute/path/remote.exs`, `scripts/check_runtime.sh --owned --config /absolute/path/owned.exs`. Both `scripts/verify_weld.sh`; B `scripts/check_consumer.sh <pit-full-project> <bridge-full-project>` and `scripts/check_hex_consumer.sh <registry-url> <public-key> <pit-tar> <bridge-tar>`. Guest `python3 python/assemble.py <new-stage> --schema <pit-proto> --build`. Use existing repository guides for exact prerequisites, sibling locations and signed registry setup. Extend existing suites/wrappers for new cases; don't claim new matrix cases already exist. Isolated explicit config for remote/owned tests; never require hidden project-specific environment flags. Real OS/crash tests and installed artifacts are mandatory before claiming their corresponding profile, not necessarily to execute every PR unit test.
