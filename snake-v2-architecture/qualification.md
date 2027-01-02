# Conformance and qualification

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.

## Development checks through 1 January 2027

The [current sources](current-state.md) use PG3 encoding and guest protocol 4.
Both x86-64 hosts ran Python and Rust with Direct and Independent custody,
locally and through an agent. Each combination ran with managed stdio,
application mTLS alone and application mTLS with diagnostics. All 48 cases
checked the actual guest, selected native resources, call result and cleanup.
The application carrier uses TLS 1.3 with mutual authentication and disables
session resumption tickets.

| Execution host | Network path into the host during the matrix | Confirmed cleanup |
| --- | --- | --- |
| Linux under WSL | Direct from Windows | Process group |
| Windows | Temporary interop relay on loopback from WSL | Windows Job |

The relay also carried incoming application connections when the controller
listened on Windows. A focused follow-up exercised all 20 affected cases directly.

### Direct WSL and Windows follow-up

With WSL in NAT mode, the controller used the Windows address on the WSL
adapter. The signed agent listened there and advertised a reachable data
endpoint. All twelve Windows-target combinations passed directly. The eight
hybrid and custody-only combinations in the opposite direction connected
from the guest to the Windows controller directly. Both groups checked
the guest identity, generated calls, stream resources and confirmed cleanup.

A packet trace and Windows Filtering Platform events identified separate
blocks for the agent and the Erlang controller. The operator allowed the
signed agent. The callbacks used a temporary inbound exception restricted
to the WSL peer, Windows adapter, controller executable and test TCP ports.
The original controller block was restored. A new installation needs its
own network policy. For a local reproduction, select fresh listener ports
and keep the Linux namespace path short enough for the session socket.

### Failure checks

- With a full 1,024-byte output window, both controllers observed a fresh
  native challenge and matching pong before cancelling the original process.
  The held-reader regression also resumed and delivered all 8 MiB on both hosts.
- A lost application reply after a recorded effect produced an unknown
  outcome. A replacement completed a new call without repeating the effect.
  A separate diagnostics cut left the original record available for cleanup.
  Both hosts observed fixed guest grant expiry.
- The Independent crash and recover steps exercised whole-controller halt
  and takeover in both directions. A separate check held the TLS socket open
  across controller process death. The old client could neither use its
  existing scoped handle nor publish another. Reclaim confirmed the original
  session ID, incarnation and containment.
- Python and Rust SDK services ran over mTLS without Sub on each host.
  After a malformed span was refused, valid calls still completed on the
  same session. A failed finalizer preserved the copied result and quarantined
  the endpoint. The external owner observed and completed process retirement.

### Checkout fixtures and build paths

At Sub `2eeba54`, Pit `e7f43c8` and Bridge `ed48bdb`, each host passed
11 focused async ExUnit cases and two Python frame tests. Both hosts
also verified the native certificate chains and DER output. All 72
decoded vectors matched the previous corpus. Only JSON formatting changed.

Pit generates the workspace and Python source-package copies from
`contracts/frame-source.json`. From `snakepit/integration/contracts`,
run `mix snakepit.frames --check` to compare both. The guest schema is
reviewed directly. An async test checks how it narrows the core trace.

ExUnit issues case-local credentials and records each external effect
before replying. A held finalizer waits for explicit release after the
sibling has completed. The Python SDK and installed application still run
in real interpreters. The two opt-in commands run from each repository's
`integration/contracts` directory with its development prerequisites.

| Repository | Command |
| --- | --- |
| Snakepit | `mix test --include slow test/python_tls_test.exs` |
| SnakeBridge | `mix test --include slow test/python_application_test.exs` |

Sub normalizes external cache paths before checking containment. The
Windows default cache passed the source check and Cargo compiled the
helper. Installation on that host requires the approved development
signing session. The signed consumer completed all five application cases.

### Direct deadline regression

On Sub 4382d2f the async reducer test waits for the input producer and
stdout reducer to enter user code in the same session. Its test clock
then supplies the original deadline at the first collection step. Both
x86-64 hosts observed a run timeout, both workers exiting, confirmed
cleanup for the original session and removal from lookup. The ordinary
Run timeout case also passed. The product budget still includes startup.

The earlier 1,500 ms test could expire during the local spawn wait.
That outcome gives no evidence about callback cancellation or which
startup step took the time.

### Evidence boundary

The deployment matrix used Bridge `19b3e4f` with repairs through Sub
`0a79366` and Pit `5dcb2d4`. The attached-service checks used the
development SDKs and Pit `8e853b8`. The 20 direct cases used this same
Bridge and Sub pair with Pit `8e853b8`. They cover source consumers.
A direct comparison used Python `math.sqrt` and Rust `hex::encode`.
Earlier runs included 58 sealed Bridge cases per host and Sub platform
checks at `e78e79d`, including local installation, immutable artifact
checks and detached source consumers. The original placement skip was
exercised separately under a restrictive Windows Job. The broad suites
were not repeated at the final pins.

## Historical carrier and binding review · 30 December

The previous stack paired Pit `44b62e5` and Bridge `af6f224` with Sub `741bcfb`.

### Review verification

Both WSL and development-signed Windows passed the workspaces, native and Python checks, 40 resealed contracts, production launch and local examples. Rust decoding now moves child values into their parent directly and bounds raw backing storage before reserve. The concrete result alias and the borrowed generic input regressions passed as live generated calls on both systems. These packages were already known.

Both controller directions ran generated Python and Rust over authenticated Independent stdio. The Windows controller used localhost forwarding to Linux. The Linux controller used a temporary interop relay to Windows. A rejected certificate closed the connection before submission. A changed profile digest produced an agent authorization refusal. Neither added a reservation. A renewal was observed beyond the first term. Suspending the guest controller in a separate case produced native expiry. After one flushed Python dispatch marker, abrupt VM exit and fresh-controller reclaim of the original identity left exactly one marker. Cleanup was confirmed at process-group strength on Linux and Job strength on Windows. This covers one interrupted operation and management cleanup. It provides no general exactly-once guarantee, resumed handles, remote IPC or WAN coverage.

### Coverage limits after the repairs

The review sampled two further sets of ten Python modules and ten Rust crates each. WSL and Windows agreed on the following counts. Per set and language, require 9/10 selection-only calls, 18/20 positives, 10/10 exact refusals and zero hard failures. A complete package passed both calls and the exact negative.

| Set | Selection only | Live positives | Exact refusals | Hard failures | Complete packages |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python 1, diagnostic only | 6 | 12 | 9 | 0 | 6 |
| Rust 1 | 9 | 18 | 8 | 0 | 7 |
| Python 2 | 9 | 17 | 9 | 1 | 8 |
| Rust 2 | 7 | 14 | 8 | 2 | 6 |

The first Python runner compared component lists with dotted names. The table shows a diagnostic rerun after correction. The original round is invalid for qualification. Batch 2 used the corrected runner from the outset. Some Rust calls specified the parent crate instead of the observed submodule, and two calls supplied text to a byte binding. The Python runner could not find the optional positional-only arity of `threading.stack_size`. Hard failures here include failures before invocation. No negative was observed executing. Missing discovery and mismatched reasons still count as failures. The two-batch qualification remains open. This text-heavy sample cannot establish coverage for arbitrary libraries.

### Earlier results

- **Slice 3 (PG3 compact binary codec, Pit `7f59543`, Bridge `0c98262`):** Qualified on both x86-64 WSL Linux and development-signed Windows across all 7 Pit Mix projects (`mix ci`), Rust Clippy + 24 tests, Python 37 tests (including adversarial 7 MiB frame rejection under `< 64 KiB` peak RAM), 3-way differential fuzzing across Elixir/Python/Rust (`1,728` cases across seeds `41, 42, 20261230`, default + `preserve_order`, identical `input_sha256` on both hosts), mixed-version refusal (`schema: 1` manifests rejected fail-closed as `:invalid_manifest`), and all 40 re-sealed Bridge `integration/contracts`.
- **Slice 4 (discovery quality & fresh unexposed blind holdout, Bridge `6c4b65b`):** Qualified on both x86-64 WSL Linux and development-signed Windows across all 7 Bridge Mix projects (`mix ci`), Rust Clippy + 8 tests, Python 24 observer + 31 guest tests, `examples` (`:stdio`, `:local`, `MIX_ENV=agent` zero-Rust compile), 40 sealed contracts, and 5 live PG3 development witnesses (`avif-serialize`, `arrayvec::ArrayString<16>`, `base64` with `allow_deprecated`, `ast`, `xml.etree.ElementTree`). On the pre-reveal frozen blind holdout (10 strictly disjoint Python stdlib modules + 10 strictly disjoint offline Rust crates × 3 tasks = 60 tasks/host, zero post-reveal edits), both hosts produced identical outcomes: **Python Batch 1 passed all thresholds** (`P1 9/10`, `P2 9/10`, `18/20` live PG3 oracles, `10/10` exact semantic N1 refusals, `0` false acceptances, `0` hard failures); **Rust Batch 1 did not clear the gate** (`P1 8/10`, `P2 7/10`, `15/20` live PG3 oracles, `8/10` exact N1 refusals, `0` false acceptances, `1` hard failure on `strsim.p2` exposing a concrete `Result` type-alias expansion bug in `observer/src/lib.rs:2081`, caught at runtime by `Settlement.assess/2` as `:invalid_foreign_result`, plus a free-function `&T` monomorphization gap on `bincode.p2`). See the review above for the repairs and remote evidence.

The local examples exercise Direct and Independent through stdio and IPC, plus both custody modes together. Linux uses a BEAM socket owner for local IPC and Windows uses the named-pipe helper. AArch64 availability is guarded in source and remains untested here. Client-only startup, controller crash and reclaim, substituted helper digest refusal and the agent-only build without Rust have separate checks.

Earlier tests with Pit `cae5f36`, Bridge `32574be` and the same Sub ran Python and Rust over authenticated agent stdio in both directions between WSL and Windows, with local forwarding or an interop relay. Reclaim confirmed group cleanup on Linux and Job cleanup on Windows. The timeout experiment did not count invocations or independently establish lease expiry. The local regression suite does not renew cross-host evidence.

Library coverage remains experimental. A follow-up batch at Bridge `e24ce8c` yielded 10/20 Python and 11/20 Rust positives per host. Some negative cases stopped at generic selection errors. The complete unseen-library gate remains open.

## Single Sub application and binding review · 30 December

The preceding review on WSL and development-signed Windows used Sub `741bcfb`, Pit `cae5f36` and Bridge `32574be`. The full Snake run used Pit `c8d1a39` and Bridge `bdc1919`. After guide edits and a final compiler restriction on unqualified resource names, we repeated Bridge workspace CI, generation, sealed contracts, production execution and Direct stdio examples.

- Workspace CI (`mix ci`), formatting, and boundary checks across Snakepit and SnakeBridge (including 16 `snakebridge_runtime`, 20 `snakebridge_compiler` with `StructuralFFITest`, and 10 `snakebridge_observer` async ExUnit tests), plus 94/94 Python wire/runtime/guest/observer tests (including `static_analysis` and `"dynamic"` bounds) and Rust Cargo Clippy (`-D warnings`) + workspace tests (including observer AST and recursive guest codec round-trips) on both hosts.
- All 40 sealed `integration/contracts` (including local IPC and slow) and production `full.exs` with `sub_host`.
- Basic, concurrent, and media examples (64 generated Python and Rust exports; Python manual `"types"` reduced from 23 to 2) over stdio and the local relay under Direct, local Independent (`apps/sub` / `SubInd.Local.client()`), and same-VM Combined Direct+Independent.
- Controller halt followed by original-domain reclaim confirming group cleanup on Linux and Job cleanup on Windows, substituted helper SHA-256 refusal at `:artifact_integrity`, client-only closure, and remote-only `MIX_ENV=agent` (`apps/sub` with `config :sub, native: false`) build and boot with Cargo/rustc/rustup stripped from PATH and zero `priv/native` binaries.

The Windows cleanup wrapper initially returned a failure after the application checks. The fixture waits 12 seconds and the adapter permits 30 seconds of retention. A separate signed retirement check succeeded for both namespaces before removal.

### Earlier exploratory evidence

At Bridge `be90f89`, selections changed after overload refusals. This was a development trial. Blind generalization remains unmeasured. The WSL trial ran across 13 previously unseen libraries (33 live operations with confirmed containment cleanup): 6 Rust crates (`hex`, `crc32fast`, `shlex` returning `Option<Vec<String>>`, `memchr` returning `Option<usize>`, `semver` two-handle `VersionReq::matches(&self, &Version)`, `libm` tuple returns; `shlex::try_quote` honestly refused as `borrowed_return_lifetime`; `crc32fast::Hasher::finalize(self)` move-consume verified with `:stale_handle`) and 7 Python modules (`urllib.parse`, `base64`, `html`, `statistics`, `zlib`, `tomllib`, third-party `idna`) with zero manual `"types"` declarations (`urllib.parse.quote` and `urlsplit` honestly refused as `ambiguous_stub_overload`).

Current-pin remote Snake qualification, detached upgrades, streaming/callbacks/bulk transfer, and the full pool and attached parity matrix remain separate gates.

## Linked consumer evidence · 28 December

At Bridge a565742, Pit 0aa3369 and Sub 717a481, WSL and signed Windows passed both repositories’ CI and boundary checks, the 40 contract tests including local and slow, production pool and pool-disabled runs, Direct and Independent examples with local relay coverage, and the client-only compile. Seven generated files matched after regeneration on each host. The seeded PG2 comparison agreed across Elixir, Python and Rust on 604 cases on each host (seed 41).

A generated Rust call combined an owned byte vector, a borrowed UTF-8 separator and a borrowed byte slice. It exercised separate ranges in one request, including empty ranges. Both hosts ran the JSON, gzip, image and Markdown workloads.

A fresh WSL author project exercised a Python keyword-only operation with live nullable annotations and an imported Optional alias in its stub. Omitting the argument returned 21, passing nil returned −1 and passing zero returned zero. The invalid value 101 was rejected. The reviewed generation repeated with identical output. See the [author guide](https://github.com/nshkrdotcom/snakebridge/blob/a565742f3d5bf02fa7d2cafded8546d08bc99ddd/guides/onboarding.md) for Python and Rust instructions.

Earlier focused checks are separate from the final matrix. On WSL, a separate Cargo consumer exercised two aliases, statrs and an explicitly selected cfg declaration. Repeated generation was byte-identical. A feature change invalidated the approval. With a fresh plan, the compiler rejected the disabled target. Python math and mixed positional and keyword calls ran in the same consumer. Through the local relay, a 1 MiB NUL string reached each serializer and returned a completed output-limit error. One additional input byte was rejected before dispatch. Both guests then served a valid request.

Each guest completed 64 rounds on each host with 2 MiB of diagnostics per round, normal calls, expected failures, scoped resources, a stable process ID and confirmed cleanup. In separate VMs the Independent controller halted after lease renewal. Both languages recovered the original sealed attachment and reported cancelled root termination under the WSL group or Windows strong scope.

Both hosts built all 11 active library archives. A temporary signed registry containing the coordinated WSL archives supplied two detached consumers on each host. The generated client pulled in only Runtime and Pit Core. The separate host added Bridge and Pit. Both loaded the generated digests. WSL used Elixir 1.18.4 and OTP 28.5 for these installs. No public publication occurred.

These runs leave remote routes, recovery across upgrades, arbitrary overloads, complete Rust item enumeration and installed Sub providers unqualified. Earlier agent trials used a different Python command. Reapprove the exact target argv before repeating them.

## Further qualification

Start with the [minimum direct gate](20261219/acceptance.md). The catalogue below also covers optional profiles.
[Architecture](README.md) · [Requirements](requirements.md) · [Interfaces](interfaces.md)

The acceptance cases below define observable required behavior. A supporting profile is qualified by recorded execution evidence: exact artifact and toolchain identities, environment, fixture or seed, command, result, logs and exclusions. Distinguish prerequisites, deterministic state-model checks, live interoperability, actual containment and deployed artifact checks. Use deterministic barriers for races rather than timing-only sleeps. A fake manager or pure codec cannot establish physical reclamation or live cross-language compatibility.

## B — Reproducible qualification inputs

| ID | Stimulus / surface | Required result |
|---|---|---|
| B00 | Identify source trees, build inputs, artifact hashes and dependency graph | Exact candidate source/artifact identities and dependency graph |
| B01 | Toolchain checks, both native `check.sh`, Bridge Python/schema/runtime checks | Capture prerequisite failures separately from contract violations |

## S — Source and config

| ID | Stimulus | Required result |
|---|---|---|
| S01 | Isolated Observer plus combined roots | One Build, task pair and Python observer package; correct defining source/import location |
| S02 | Deliberately duplicated module/task/package/projected path fixture | Boundary guard rejects collision; no dependency closure change |
| S03 | Exercise every option/default and direct leaf/composition resolver | One owner for same setting, documented precedence/units; same semantic config |
| S04 | Absent/nil/false, explicit override, invalid type/range, duplicate/unknown key, nested collections | Deterministic validation, no silent merging or fallback; fail before effects |
| S05 | Two isolated runtime topologies/configs and standalone Python launch | Independent resolved policy, no hidden global reads; actual negotiated limits respected |
| S06 | Invalid topology/store alias, unsupported mode, secret-bearing inputs/status | Fail closed before launch; no nonfunctional config options, redacted diagnostics |

## N — Neutral contract and routing (native Core/Worker/Pool tests)

| ID | Stimulus | Required result |
|---|---|---|
| N01 | A lacks operation, B supports; stale A eligibility | Select structurally suitable B or proven non-dispatch bounded reselection; Endpoint final check |
| N02 | Unsupported/missing capability, invalid request, observation-less explicit local binding | Strict remote fails closed; local narrower contract explicit; invalid request no bouncing |
| N03 | Rejected candidate then second target, late mismatched frame | Correlated logical/semantic identity, separate selection span, stale terminal never settles |
| N04 | Scoped close under exclude/drain and incompatible ordinary deployment requirement | Original cleanup route preserved; scope/fence/auth still enforced; no migration |
| N05 | Subscriber/source restarts, old token/sequence, Pool queue saturation | Derived observation invalidated, bounded resubscribe; no busy broadcasts or guessed physical capacity; reservations consistent |
| N06 | Completed semantic error with cleanup failure, unknown create with no token, minimal fallback terminal | Physical result, delivery, cleanup distinct; known obligation counts not heap census; no fabricated rejection |

## W — Wire / interoperability contract

| ID | Stimulus | Required result |
|---|---|---|
| W00 | Regenerate Pit's Elixir frame and RPC bindings with protoc-gen-elixir 0.17.1 | Complete generated tree matches checked-in files byte for byte. Python descriptor, RPC paths and BEAM/Python wire vectors agree. |
| W01 | Shared positive value vectors, reserved tag escape, bytes/text, typed extension, neutral map | Both languages normalize identical specified semantics; canonical bytes only where contractual |
| W02 | Extra fields on authority-bearing tags, duplicate JSON fields, malformed handle/scope/outcome | Symmetric reject with bounded safe error; no extra field discarded silently |
| W03 | Huge decimal, structural uint/budget limits, deep nesting, invalid raw byte ranges, float special cases | Bounded conversion, exact supported values, explicit unsupported/rejected domain |
| W04 | Wrong session/incarnation/worker/attempt/epoch, malformed terminal after dispatch | Never accepted; unknown if possible dispatch; no replay |
| W05 | Terminal frame oversized after user effect; cursor/handle staged output | Minimal completed error if encodable else unknown; no leaked published resource, no rejected effect |
| W06 | Matching proto but incompatible body/semantic/capability/ABI | Negotiation before ready rejects; no permissive decoder fallback |
| W07 | Actual independently deployed compatible release combinations | Match supported contract, pass positive/negative live calls; incompatible combinations explicit fail |
| W08 | Ingress saturation, renewal/close concurrent with long serial call, bounded decode | Qualified control progress and bounds; lease expiry not proof of destruction |

## Y — Python semantics and cleanup (guest + live channel + native paths)

| ID | Stimulus | Required result |
|---|---|---|
| Y01 | `{'z':1,'a':2}` both directions, ordered keyword pair input and dynamic/generated calls | Python observable iteration/kwargs order preserved; unordered Elixir map explicitly different convenience |
| Y02 | Omission vs None, repeated kw name, key types/equality, tuple/list, bytes/text, exact bounded integer | Exact supported semantics and duplicate/unsupported rejection; not stringification |
| Y03 | Copy/strict copy/ref, cyclic graph, alias and materialization, scoped receiver | Declared identity/alias policy; no silent loss or unauthorized export; materialize not release |
| Y04 | Native coroutine, Future, async generator/iterator direct/nested, sync returns activity | Completed unsupported managed activity error; safe known owned disposal only, no guessed cancellation |
| Y05 | Managed cursor `next` produces cyclic/oversized item; exhaustion/error; raw `__next__`/passed as argument | Invalidate after unpublishable advance; managed bypass denied or explicit irrevocable raw escape; aliases fenced |
| Y06 | Constrained reflection bypass; adapter prepare effects then error | Guest authorization before lookup; effectful path cannot report proven non-dispatch |
| Y07 | Arbitrary finalizer increments then raises; repeated explicit close/lease sweep; Hello | Exactly one managed invocation by default; failure retained; no unverified re-lease |
| Y08 | Explicit applicable retry-safe operation fails then succeeds | Bounded declared retry, no overlap, historical failure recorded and resolution explicit; arbitrary policy unchanged |
| Y09 | Finalizer lookup raises, BaseException, hang, mixed release, exhausted cursor close fails | Revocation before effect, partial/unresolved truth, primary error preserved, no fabricated success |
| Y10 | Healthy pre-dispatch close rejection; confirmed close; actual containment destroyed | Live route kept only in first case; logical vs physical proof distinct; no assertion of external effects undone |

## H — OTP, publication and lifecycle races

| ID | Deterministic stimulus | Required result |
|---|---|---|
| H01 | Kill Endpoint before/after dispatch, guest survives; terminal send lost | New local epoch but unsafe old incarnation unavailable; no inferred old completion or replay; positively verified replacement admitted |
| H02 | Registry/Children/Session/Pool restart separately; stale fenced event | Correct dependent restarts, symbolic references re-resolve, no fabricated old scopes; healthy unrelated workers preserved |
| H03 | Healthy controlled drain, finish cleanup and authorized handoff; attempt with unresolved obligation | Proven clean same-incarnation reuse under new session/epoch succeeds; unresolved case refuses; old tokens invalid |
| H04 | Lease expiry, lost cleanup response, provider custody loss, then attempted reconnect | No safety reset; no unilateral reclaim on custody loss; positive recovery proof required |
| H05 | Scope guest commit barrier, proxy/Pool killed, original owner C alive | Session retired if handoff unresolved; no inaccessible live scope; no generic ledger |
| H06 | Deadline before submission, after dispatch, after Endpoint install, before/after consumer receipt | Only proven non-dispatch rejected; outer unknown distinct from known physical; handoff/retire correct and one caller response |
| H07 | Owner dies during scoped work/cleanup, finalizer failure | Original affinity cleanup, ownerless obligation retained; unsafe incarnation not reused |
| H08 | Direct and pooled scoped handle export delivery loss; late matching terminal | Publication protection same as open scope; late completion recorded, no token revival or replay |
| H09 | Drain/exclude, Pool/Endpoint restart, desired persistent withdrawal | Volatile actions reset only as documented; desired withdrawal reapplied before admission; cleanup path intact |
| H10 | Planned retirement vs abrupt provider loss during active work | Withdraw first when planned; involuntary uncertainty explicit; no independent lifecycle bypass |

## C — Custody and record compatibility (generic obligations; alternative Systemd / filesystem design)

These cases retain the alternative Systemd provider gate. For the actual Sub adapters, qualify the original VM witness or private SubInd record, native group/Job containment, authenticated agent, exact launch identity, controller loss and positive reclamation using the current consumer below. Do not run a Systemd scenario as evidence for Sub.

| ID | Stimulus | Required result |
|---|---|---|
| C01 | Launch A, connect B with same logical ID/shared credential | Wrong peer refused; exact authenticated server proof tied to actual contained launch |
| C02 | Correct peer, rotate launch proof, stale peer after replacement | Ready only after correct proof; reclaim identity matches executing incarnation; no stale acceptance |
| C03 | Crash at temp write/sync/publish/directory sync before launch | Complete durable record before launch or no launch; no unsafe deletion of uncertain final record |
| C04 | Lose accepted manager launch reply, delayed job, missing receipt | Reconcile original intent; no overlapping launch until positive absence/no pending job |
| C05 | Restart BEAM/manager, remove desired worker, change current naming/options | Declared store still reconciles recorded original identity; retain unresolved record |
| C06 | Repeated positively reclaimed intents exceeding active record bound | Safe retirement keeps store usable; unresolved entries not evicted |
| C07 | Corrupt/unknown record, permissions/symlink/alias, authority lost | Preserve record; fail closed unsafe mutation; read-only diagnostics, no blind kills |
| C08 | Old supported record read by compatible newer host; planned update with valid custody | Original identity and reader contract preserved; no forced hard reset for mere release change |
| C09 | Exclusive custody transfer vs concurrent old/new controllers; incompatible format | Never concurrent authority; incompatible record remains intact; migration only explicit qualified case |

## G — Generation and independent artifacts

| ID | Stimulus | Required result |
|---|---|---|
| G01 | Golden canonical Plan/input digest in clean roots and supported toolchains | Stable expected identity where promised; path-independent semantics; digest computed once |
| G02 | Reorder unordered set vs ordered inputs; change semantic facts/provenance | Correct identity changes; distinguish structural compatibility from artifact/provenance changes |
| G03 | Host namespace, cross-generation export/path, metadata/framework collision | Rejected before write; Compiler remains pure |
| G04 | Forged Plan, partial output, modified manifest/hash, unexpected file/path traversal | Validation/integrity checks fail safely; no unsafe write |
| G05 | Tamper with bytes and matching manifest, expected trusted digest, independent replan | Integrity ≠ origin; explicit expected artifact and reproducibility verdicts distinguished |
| G06 | Native generated exports, dynamic calls, old compatible descriptor vs unsupported ABI | Correct semantic ABI/receiver/ordered kwargs; reject unsupported before dispatch |
| G07 | Mismatched canonical proto and generated stubs | Assembly rejects actual descriptor mismatch |
| G08 | Source and detached mixed Direct/Full consumers | One canonical owner per shared OTP app, module and asset. No checkout dependencies in the detached candidate |
| G09 | Wheel/sdist build and install in clean Python | Intended guest entry point/imports; no Observer, independent artifacts |
| G10 | Independently released supported combinations and rollback order | Tested compatibility matrix with actual package hashes and known exclusions |

## E — Environment and approval

| ID | Stimulus | Required result |
|---|---|---|
| E01 | Missing interpreter, desired lock but wrong installed libs, alternative approved environment | No implicit fallback/install; evidence distinct from intent; host policy explicit |
| E02 | Ambient cwd/PYTHONPATH/PYTHONHOME shadow, direct Resolution, duplicate environment keys | Intended actual module loads or reject; legitimate child-only workload vars remain |
| E03 | Changed authority, deployment or policy after compatibility review | Require current approval and a fresh grant for dynamic authorization. Reject stale evidence before effects |
| E04 | Failed observation import/native descriptor, bounded output/time | Accurate provenance/availability, no implicit compile-time observation; no containment overclaim |

## Q — Integrated qualification

| ID | Stimulus | Required result |
|---|---|---|
| Q01 | Actual local + remote TLS attached and owned public vertical slices | Runtime API through real BEAM→Python in each supported profile; correct distinct ownership |
| Q02 | Planned compatible rolling member update with other worker serving | Scoped cleanup route, re-admit after verified readiness; failure/rollback explicit, no transparent migration claim |
| Q03 | Same library case native Python vs dynamic/generated BEAM | Exact discrete comparison, justified numerical tolerances, type/shape/identity/error semantics |
| Q04 | Status/crash/Telemetry and constrained exception carries fixture secret | No secret or raw payload leak; stable approved error, opt-in bounded trusted debug |
| Q05 | Reused Context, reselection, internal cleanup, slow telemetry callback/load | Fresh causal spans and honest bounds; no authority through telemetry; documented integration risk |
| Q06 | Seeded property/fuzz value, kwargs, error and cursor cases | Minimized failures retained; no hidden coercion or silent skips |
| Q07 | NumPy/SciPy/tabular/ML/general libraries selected matrix | Explicit support by feature/version/profile; exact vs tolerance vs unsupported differentiated |
| Q08 | Repeated resource/iterator/model workloads and recovery under measured load | Bounded actual ownership/cleanup and qualified performance envelope; no leak assertions without proof |
| Q09 | Extended artifact/version/environment tests | Published reproducible matrix, unsupported/skip reasons, no unqualified universal claim |

## Qualification execution surfaces

The active scope comes from each repository's root `mix.exs` (`blitz_workspace`), with qualification-only fixtures identified in its comments. The [source baseline](current-state.md#active-development-scope) records the exact selected roots. From each owning repository, `mix ci` runs the active workspace format and test checks; the Pit and Bridge `scripts/check.sh` wrappers add boundary checks and owning docs. Run native, Python, prepared guest and detached checks only at their owning entry points. Strict Credo and production Dialyzer evidence must use the same active scope. Future gRPC/Protobuf and Jobs suites and regeneration are not active gates. Their standalone tests and retained design cases remain available for future work.

The current commands are taken from the source guides, not executed for this reconciliation. Use sibling checkouts, pinned OTP/Elixir, uv and Cargo; follow Bridge `guides/contract_development.md` and `examples/README.md` for the signed Windows setup and Independent route histories.

```sh
# From snakepit
cd integration/contracts
mix deps.get --check-locked
mix test --warnings-as-errors --seed 41
# From snakebridge
./examples/run_all.sh
elixir scripts/check_boundaries.exs
scripts/prepare-linked.sh
scripts/check_python.sh
scripts/check_runtime.sh
cd integration/contracts
./run-prod.sh full.exs
./run-prod.sh measure.exs >_build/results.jsonl
```

Both workspace `scripts/check.sh` commands and `scripts/check_runtime.sh --offline` are source checks. The offline consumer of the latter is included in Bridge routine QC; avoid repeating it merely to exercise a second entry point. Pit `scripts/check_frames.exs` and the shared frame corpus exercise current codecs. Use the separate local IPC helper build and `mix test --include slow --include local --warnings-as-errors` only after preparation. The Independent consumer uses explicit `live`, `crash`, `recover` and cut histories in separate VMs under its selected configuration; test each agent direction, denials, original identity and cleanup on the target. A test file or documented command is not proof that the run passed.

The existing B–X/FND cases remain the broader design acceptance matrix, not routine active QC. Future attached gRPC, Systemd alternative, rich language features, semantic durable jobs and distributed authority need separate evidence before promotion. Protobuf regeneration and future standalone suites are not active obligations. Detached source/release development evidence is recorded in [current state](current-state.md#qualified-development-evidence); signed package-registry installation/publication is outside the current development scope, without relaxing Windows development signing. Fresh authenticated tests require the approved route and scope; earlier results do not prove final-pin remote support. No absent or obsolete script should be treated as a gate command.




## Differential Python interoperability

- Establish a native Python oracle and invoke the same case through direct guest, actual BEAM serial generated path and, when selected and separately qualified, attached gRPC dynamic API. Use pinned environment manifests and record exact library/Python/ABI/host/device versions, seed, execution profile, inputs, outcome and error facts. Native comparison is in the same environment/seed; compare normalized semantic observations, not repr strings or object addresses. Keep guest/transport faults separate from library unsupported features.
- Case records declare operation, inputs, expected type/value/identity properties, result policy, scope/cleanup, supported/unsupported classification, comparator and environment. Run property-based/fuzz vectors for bounded nested values, insertion order and edge types; use minimized failing fixtures. For arbitrary references test semantic identity through `is`, mutations and materialized observations, not copied object identity. Test errors/omission/defaults and receiver binding, not just return values.
- Exact comparator for ordering, names, types, booleans, integers, bytes/text, discrete shapes and error class/semantic state. For numerical operations: dtype/device/library-specific `rtol`/`atol`, NaN and infinity masks, signed zero where meaningful, shape/dtype/stride/alias assertions; compare exact transport bits when pure codec roundtrip demands it. Justify tolerances per case against native algorithm variability; no global tolerance hiding lossy conversion. For stochastic ML use explicit seeds and meaningful invariants or measured distributions with documented methodology. CPU baseline; GPU qualification only on available approved hardware, explicit skip reason otherwise.

### Representative library cohorts

| Cohort | Representative packages / Python surfaces | Required semantics to exercise |
|---|---|---|
| Standard language/runtime | builtins, collections, itertools, decimal, datetime, pathlib, contextlib | ordered dict/kwargs, key semantics, precision/timezones, descriptors, iterators, context lifecycle, explicit unsupported type/domain |
| Scientific/numerical | NumPy, SciPy | scalar types, arrays, shape/dtype, noncontiguous views, signed zero/NaN/Inf, complex/domain limits, errors, copy/ref/materialize |
| Tabular/data | pandas, Polars, PyArrow | column/index order and dtypes, null vs NaN, categorical/timezone, record/iterator, reference vs copy, explicit unsupported conversions |
| ML/statistical | scikit-learn, PyTorch; optional TensorFlow/JAX where deployment supports | fit/predict state, estimator/descriptor, device/dtype, model identity, large values, exception and lifetime; GPU optional separately |
| General ecosystem | Pillow, Pydantic, HTTP/data fixtures without external credentials | binary data and image types, class/static/native descriptors, validation errors, kwargs/defaults, context-manager close and side effects on isolated fixtures |

Select representative supported operations and classify coverage for each library/version, then expand breadth and stress. Don't claim the initial bounded tagged-value profile copies tensors/arrays that require future specialized data planes; reference/materialization or explicit unsupported result is correct where documented. Tests should drive support additions inside existing Bridge semantic boundaries, not neutral Core or a universal tensor IR. No implicit package installation during tests/compile: prepare environments explicitly; optional/heavy environments separate from quick checks.

### Execution tiers and report

- PR: shared canonical vectors, minimal stdlib/native API differential cases, focused regressions for changed code; deterministic and bounded. Run native and Python paths.
- Integration: broader real-library matrix for selected pinned environments, generated and dynamic calls, scoped state, cursor/cleanup and deliberate failures. Capture full per-case outcomes, unsupported/xfail reason and link to issue; distinguish environment missing from genuine semantic mismatch.
- Release/periodic extended: full supported-version matrix and larger randomized/stress cases, repeated resource creation/release, long-running model state, bounded payloads, recovery and deployment artifact form. Compare resource growth/latency and semantics to baseline; record regression thresholds derived from measurements, not invented universal tolerances.

Exit report shows totals by library/version/feature and exact/matched-tolerance/explicit-unsupported/fail/skipped, minimized discrepancy and fixture, profile and environment. A claim of support requires executed positive and negative coverage at that combination. No silent lossy path or unexplained regression in the supported domain. Broader library coverage is qualified incrementally.

## Local durable job gates

[Decision status](local-jobs.md) distinguishes durable acceptance from execution and settlement.

J01 covers committed acceptance, conflicting digests and concurrent submission. J02 drops the caller after a side effect and queries the original receipt after restart. J03 rejects a stale runner fence. J04 loses the runner before terminal commit and checks that the effect remains unknown without replay. J05 covers cancellation, deadline and storage failure. J06 checks the durability claim on persistent media. Record each supported environment and any gaps.

J07 covers a deployment change before claim. Queue work for releases A and B in that order. A B worker must skip the first job and execute the second. After a fresh A worker starts, the first job may run once if its original budget remains. Reusing the submission key with another release must report a conflict.

J08 loses the acceptance reply on A and restarts the client on B with only the submission key. Lookup returns the original retained ID without submitting or dispatching work. After authorized pruning, lookup reports a miss.

| Host outbox crash case | Required observation |
|---|---|
| J09. Crash after committing invoice 73 and its outbox entry, before submitting to Snakepit. | On restart the invoice and pending entry both exist. Dispatch the saved release and inputs and record the accepted job ID. Rolling back the original transaction instead leaves neither record and triggers zero submissions. |
| J10. Crash after Snakepit accepts the request, before the host records delivery. | Within key retention, two dispatchers repeating the saved request obtain the same original ID and the host records one delivery. If recovery instead occurs after pruning, a lookup miss leaves the entry unresolved and triggers zero automatic submissions. |

## X — Ecosystem scale and integration economics

The [ecosystem vision](vision.md) sets an expansion hypothesis: reduce repeated integration engineering across unrelated foreign libraries without weakening causal, resource, admission or custody guarantees. These are additional gates for the corresponding ecosystem-scale claims, not prerequisites for a narrow direct release. The X-identifiers correspond to [integration scale requirements](requirements.md#integration-scale-requirements). No gate is claimed executed by the design.

| ID | Public experiment | Required evidence |
| --- | --- | --- |
| X01 | A detached Rust-only copied-call consumer uses the smallest qualified backend; compare dependency closure and invocation path with Full | No unselected Python, gRPC, pool, jobs or managed lifecycle dependency; no fake scope or worker; actual admission and correlated outcomes; measured native and integrated baselines |
| X02 | Generate a cohort from pinned, unrelated Rust libraries and selected Python packages, including unsupported shapes and one reviewed facade | Shared pipeline and paired artifacts; bounded scope; counts of unique observed, selected, emitted, compiled and qualified operations plus exclusions; reproducible plan/docs; independent native oracles |
| X03 | Execute one compatible copied operation through two separately qualified backend profiles; withdraw an approval or demand external isolation | Same operation/interface identity where semantics match, separate artifact and deployment evidence; denial before effects on incompatible profile; no silent downgrade or replay |
| X04 | Install a detached mixed Direct/Full consumer that includes independent generated integrations | One owner for every shared app/module/asset, correct imports and no checkout dependency, documented minimal and Full closures; no publish claim until actual artifacts pass |
| X05 | Add an unrelated library and upgrade an existing dependency; compare against a bounded handwritten slice or recorded equivalent baseline | Review and effort ledger, changes classified by shared frontend/backend, domain facade and repeated glue; identity stability for unchanged operations; explicit changed contracts and renewed approval; failed experiments included |
| X06 | Exercise a further language frontend and a composed OTP workload with distinct copied, resource and event lifecycles as supported | Native semantics preserved or explicitly excluded; no new language-specific Core dependency, generic lifecycle emulation or weakened authority; independent fault and resource evidence for each supported profile |

For X01/X03 record exact environment, workload, payload sizes, dependency closure, cold and warm latency distributions, throughput, allocation/copy and queue behavior as applicable. Do not claim zero overhead; separate native computation from observation/build, initialization, transport and runtime adapter costs. For X02/X05 keep per-library counts and denominators, human effort by category, handwritten changes and generated output separately, and upgrade/review results. Record actual limitations and failures, not just the successful cases. See [measurement method](vision.md#8-measure-the-marginal-cost-of-the-next-integration). Set regression budgets after representative baselines exist. A model fixture cannot establish native performance, live fault isolation or detached package ownership.

## Foundation architecture conformance (not run)

The following are future public contract scenarios, not executed tests or evidence. Existing minimum-release claims remain blocked until the relevant real tests run; extra ecosystem profiles are independent gates.

| Gate | Required witness / negative case |
|---|---|
| FND-01 | Emit both language artifacts, docs and manifest from exact pinned reviewed records; changed plan or emitter pair mismatch rejects. No re-observation or re-selection. |
| FND-02 | Approved pair A cannot execute changed route, arguments or receiver; stale request/authority/deployment grant rejects; contract-bound nil ref rejects; missing Python table refuses. |
| FND-03 | Worker maps real incarnation into resource domain; local native resource need not fake worker identity; stale domain/scope, wrong owner and unsupported cross-domain route reject. |
| FND-04 | Third frontend can use explicit adapter seams without modifying Pit Core; unknown ABI rejects, no runtime discovery. |
| FND-05 | Native-local token cannot be serialized as Value; transfer profile must establish format, bounds, locality, synchronization and release. |
| FND-06 | Alias rename with established canonical origin, docs edit and sibling additions preserve existing contract; independent origins/projections distinguish; multiple interface versions may coexist. |
| FND-07 | Two detached generated packages compose canonical runtime ownership without Full/build tools; incompatible namespace and unapproved artifact fail. |
| FND-08 | Rejection differs from completed semantic error and unknown across profiles; referenced durable prototype rejects; future durable/stream tests establish authorization and recovery. |
| FND-09 | Contradictory hard requirements and disjoint fences reject; suitability/availability cannot replace final admission or reservation. |
| FND-10 | Review change in pair, public shape, recipe, license and native artifact independently; changed approval remains explicit. Measure authoring, facade, tooling and upgrade effort separately. |

Negative cases include startup and reconnect warmup under a revoked policy, stale admission during scope creation, a frontend dropping the operation pair, a result validator receiving a rejected call, an emitter changing arity, and two implementations claiming one exact pair in a single dispatch table. Reject conflicting origins. Use independent deployment facts in all admission fixtures. A dynamic receiver exercise cannot qualify generated receiver support.

The [current source build](initial-build.md) exercises `DiscoveryIR`/`SemanticIR`/`LoweringPlan`, canonical `rustdoc` AST + `RustType` recursive compositional codecs, typed `ResourceSlot` receiver constructors/methods/attributes, Python `griffe`/`mypy`/`stubtest` tightening with bounded `"dynamic"` fallback, and scoped handle lifecycles across the maintained examples. Native-local resource execution, additional language frontends, public release packaging, streaming, bulk transfer, durable contract admission, and capacity reservation remain separate gates. See [foundations](20261219/foundations.md).
