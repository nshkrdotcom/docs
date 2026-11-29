# Evidence, qualification and review

[Architecture](README.md) · [Implementation status](implementation-status.md) · [Current interfaces](current-interfaces.md) · [Acceptance matrix](remediation-plan/04-acceptance-matrix.md)

## 1. Current edition: source baseline and status

**Substantial source remediation is present; complete skeleton conformance and qualification remain open.** This edition targets `snakepit-remediated.zip` and `snakebridge-remediated.zip`, compared with their exact original `*-20261128-215357.zip` inputs. They are uncommitted working-tree deliverables, not new commits or public releases. The older `*-210719.zip` audit is a separate historical baseline. No source files were changed in this documentation edition.

| Repository | Original → delivered files (excluding Git) | Changed paths | Git entries original / delivered | Static Python AST |
|---|---|---|---|---|
| snakepit | 92 → 93 | 1 added, 0 removed, 20 modified | 694 / 694 | 1 Python source files; 0 parse errors |
| snakebridge | 123 → 114 | 0 added, 9 removed, 35 modified | 1305 / 1305 | 26 Python source files; 0 parse errors |

The [current inventory](evidence/current-source-inventory.json) records whole ZIP SHA-256 and CRC verification, per-file hashes and modes, and exact changed paths. The [static check record](evidence/remediated-static-checks.json) reports original/delivered Git entries, content and selected ZIP metadata comparisons, plus Python parse results. These checks do not establish source compilation, executable behavior or a clean Git working tree. Archive inspection did not mutate any Git metadata.

| Evidence or gate | Current status |
|---|---|
| Uploaded and delivered archive integrity | CRC checked in this edition; exact archive hashes recorded. |
| Git preservation | Compared archived content hashes and selected entry metadata, including names, sizes, modes, timestamps and compression method. See machine-readable results. |
| Python source syntax | AST parse only; no imports or test execution. |
| Cross-language source review | Static inspection of key changed paths and contract identities. See [current interfaces](current-interfaces.md). |
| Historical independent audit | 42 Python tests passed on earlier snapshot; wrapper blocked by absent native tooling. Four counterexample cases reproduced. [Historical log](evidence/current-audit/baseline-python-tests.txt), [probe](evidence/current-audit/reproduce.py), [output](evidence/current-audit/probe-results.txt). |
| Elixir/Erlang/Mix, native syntax and compilation | Not executed; no installation attempted. |
| Python test suite, live RPC/OTP tests | Not executed on the remediated archives. |
| Actual Systemd containment, crash recovery and upgrades | Not executed; HMAC and record source mechanisms are not platform proof. |
| Schema regeneration, actual Weld, independent artifacts and detached consumers | Not executed. |
| Documentation checks | Local Markdown paths, code-fence structure and evidence JSON checked; Mermaid source retained and updated, not rendered. |

The prior historical evidence below is preserved to explain original design and remediation requirements. It must never be presented as a current acceptance result.

## Historical baseline: scope and status

The historical record below is tied to `snakepit-final-architecture-skeleton.zip` and `snakebridge-final-architecture-skeleton.zip`, not to the original RFC commits alone. The input Git snapshots were based on `3d1129ab241ea0bdd7d2fbeeab321eea83b0ae7f` (Pit) and `dc49d6332a9832341e36facb0497fe4f6f4463f0` (Bridge); the revised ZIPs are subsequent source trees, not claims of new Git commit IDs. `evidence/source_inventory.json` hashes every archived file and records whole-archive identities. That historical bundle contained documentation and evidence only; this revision also retains the existing implementation-plan directory.

**Architecture contracts are selected; native execution is unqualified.** No release-readiness conclusion is implied. Verification tests demonstrate a contract only when actually executed; authored fixture existence and lexical inspection are not substitutes. Expected implementation-phase functionality is not a missing architecture requirement. Those earlier documentation editions did not modify skeletons. The later implementation pass did; this edition does not modify them further.

## 2. Historical checks on the earlier architecture skeletons

| Check | Observed result | Meaning |
| --- | --- | --- |
| Python semantic guest | **18 passed** | Includes refusal of awaitables, result policies/materialization, cursor value/frame failure and constrained-service cases |
| Python channel, wire and lease | **11 passed** | Includes both live TCP gRPC Python tests |
| Python observer | **7 passed** | Includes native method-descriptor regression |
| Python suite | **36 passed, no skips** | Ran from extracted revised archives |
| `scripts/check_python.sh` overall | Exit 2 | All suites passed; subsequent native toolchain check blocked the wrapper |
| Python AST and shell syntax | 27 Python files, 11 shell scripts; passed | Static syntax checks only |
| Earlier archive source inventory | 92 Pit + 114 Bridge files; CRC and per-file hashes | 206 archived files, 14 Mix files on that baseline only |
| Explicit publication staging | Created and reused in disposable copy; correct public dependency substitution; authored Runtime declaration unchanged | Source adaptation only, no actual Weld run |
| Independent guest assembly | Created self-contained source staging tree with two packages, recipe, license, schema identity | Assembly only, not wheel/sdist build or installation |
| Native toolchain source profile | Blocked, exit 2 | Erlang, Elixir and Mix unavailable |
| Native schema generation profile | Blocked, exit 2 | Native tools, protoc, protoc-gen-elixir and grpc_tools unavailable |

Python version 3.13.5, grpcio 1.80.0 and protobuf 6.33.6 were available. The Python distribution declares grpcio 1.85.4 and protobuf 7.36.2; the run does not qualify those exact pins. The live TCP tests are Python-client-to-Python-server, not BEAM client proof. No fabricated Mix lock resolution, ExDoc success, projected archive, release or installed guest result is reported.

The raw run output, toolchain reports, syntax and structure checks, assembly observations and file hashes are under `evidence/`. The documentation check is lexical/link verification; Mermaid was reviewed as source, not rendered by a renderer.

## 3. Current source-to-contract inspection anchors

The current code paths and actual contract identifiers are indexed in [current interfaces](current-interfaces.md). The [C01–C12/R00–R16 status crosswalk](implementation-status.md) records which mechanisms are present, what remains partial, and the necessary next tests. In particular, no HMAC handshake test alone establishes Systemd isolation; no file hash alone establishes provenance; no successful terminal frame alone proves original-caller delivery or cleanup; and no successful Python-only run establishes the BEAM↔Python ABI. Repository-relative paths are intended for review of the exact remediated archives, not the earlier source inventory.

## 4. Reproducible acceptance surfaces

Run the following in an environment with the required native tooling and sibling repository layout. These are existing entry points, not commands already certified successful here.

| Surface | Entry point | What a future run establishes |
| --- | --- | --- |
| Native source contracts and formatting | Both `scripts/check.sh`; component `mix test` | Actual Mix resolution, compilation, ExUnit and docs/format checks |
| Independent Python subset | Bridge `scripts/check_python.sh` | Semantic, observer and channel tests; wrapper also requires native prerequisites |
| Canonical protocol equivalence | Bridge `scripts/check_schema.sh ../snakepit` | Real schema regeneration/descriptor and cross-language vector agreement |
| Local public runtime | Bridge `scripts/check_runtime.sh` | Generated/public API through actual BEAM and gRPC guest |
| Offline native compiler consumer | Bridge `scripts/check_runtime.sh --offline` | Observation inputs, Plan, emission, compiled exports and docs |
| Explicit remote attached profile | Bridge `scripts/check_runtime.sh --remote --config /absolute/path/remote.exs` | Real authenticated TLS worker with external lifecycle |
| Explicit owned profile | Bridge `scripts/check_runtime.sh --owned --config /absolute/path/owned.exs` | Supported Systemd host and actual bounded ownership/reclamation |
| Real flat products | Both `scripts/verify_weld.sh` | Actual artifact projection/verification, external dependency mapping and asset closure |
| Detached path consumer | Bridge `scripts/check_consumer.sh <pit-full-project> <bridge-full-project>` | Two ordinary detached product projects, public modules/assets and real calls |
| Ordinary signed Hex consumer | Bridge `scripts/check_hex_consumer.sh <registry-url> <public-key> <pit-tar> <bridge-tar>` | Exact candidate archive consumption with ordinary version constraints |
| Independent Python artifact | Bridge `python3 python/assemble.py <new-stage> --schema <pit-proto> --build` | Source assembly and actual wheel/sdist build when packaging toolchain is available; installed behavior requires separate test |

Remote and owned profiles use explicit trusted config files and isolated fixtures. Do not substitute custom environment-variable selectors or accidentally activate a host-control integration through ordinary local tests. An attached test is not evidence of owned containment. A signed registry must already contain the exact candidate artifacts and relevant dependency closure. The repository guides describe the necessary prerequisites and exact flags.

## 5. Important targeted contract cases

These assertions describe the architecture to preserve when implementing and qualifying the skeletons. They are not all observed passing test results.

- **Structural eligibility:** subscriber loss/replacement invalidates old token; sequence monotonic within a current epoch; no busy broadcast on every call. Pool reservations never grant physical admission. A direct caller occupying A may lead to proven `busy` rejection and bounded unscoped selection of B. Unknown/completed/scoped/scope-open outcomes never reselect.
- **Session and cleanup:** idle lease loss withdraws ready status without a subsequent invocation. A stale event cannot invalidate a new binding. Active terminal completion and resource usability remain separate. Healthy pre-dispatch explicit close rejection preserves scope; dispatched cleanup failure quarantines; ownerless obligations remain visible. No cleanup status claims remote truth without evidence.
- **Runtime isolation:** two explicitly named topologies resolve their own targets. Replacing Registry/Children does not invalidate symbolic Runtime.Ref; old resource identity is still fenced. Sharing is disallowed by default, and excluding/draining a member does not strand scope cleanup routes.
- **Custody:** store identity namespaces actual containment. Declared empty stores are reconciled. Loss of exclusive authority disables unilateral reclamation. Record and capacity obligations survive missing receipts, uncertain launch and failed cleanup. A process group is not a verified owned provider.
- **Suitability and trust:** versioned operation support and host requirements are enforced before dispatch. Generation approvals are generation/fence specific, and no implicit attestation follows from observation or absence of a policy. Constrained guest rejects reflection/resource controls before Python lookup; named adapters cannot establish independent handle ownership or fabricate settlement. Adapter preparation is required to be side-effect free; handlers are trusted deployment code.
- **Result transaction:** unsupported awaitable is completed semantic error. Strict copy exports no opaque leaves; reference needs a real scope. Cursor advancement followed by semantic or final-frame encoding failure invalidates the cursor. A response-send failure does not authorize replay.
- **Pure generation:** missing required symbols and unapproved stub-only selection fail; optional omission explicit. Metadata and namespace collisions rejected. Generated/dynamic ABI validation is explicit. Compiler identity stable across projection; generation identity computed before emission; file hashes verified separately. Observer source closure excludes Runtime/Pit; installed guest artifact excludes Observer.
- **Explicit config:** no custom dependency mode, global process topology switch or implicit interpreter fallback. Runtime, Env, compiler and build inputs supplied explicitly. Native publication output cannot contain private apps, source paths or duplicate neutral modules.

## 6. Retained acceptance additions from owner adjudication

Every selected correction C01–C12 must have a positive and a failure-path test; the detailed, ordered test backlog is in the [integrated skeleton remediation plan](remediation-plan/README.md). At minimum:

- Endpoint/Registry/Session/Pool restarts and lease loss: unsafe incarnation cannot regain admission, clean handoff can when positively proven, verified replacement works, stale tokens fail; recovery never settles an old unknown call by inference.
- Scope/handle publication barriers at guest commit, Endpoint settlement, proxy loss/deadline and caller return: known execution versus unknown delivery; session retirement default; no stranded inaccessible resource or replay. Original owner/operation correlation retained.
- Finalizer fail/hang/ambiguous effects, bounded explicitly retry-safe case, and exhaustion/close/lease cleanup: no implicit replay of arbitrary code; historical failure retained, verified recovery distinguished.
- Actual isolated owned deployment: wrong peer with plausible name/credentials rejected, original identity reclaimed, crash at record publish/launch/retire boundaries, compatible newer host recovers old record without destructive restart; unknown schema retained fail-closed.
- Ordered dict/kwargs, supported numeric/type domains, omission/None, nested activity, raw/managed cursor boundary; symmetric tagged-value/negative vectors and real BEAM↔guest differential tests against native Python.
- Same configuration conventions in both products: precedence, validation, redaction, instance isolation, no hidden defaults/global reads or nonfunctional policy options. Missing provider facts never become optimistic admission.
- Independent artifact compatibility, clean Observer ownership, manifest/provenance/approval distinctions and fresh trace spans; test exact supported combinations and reject incompatible ones before ready.

These are proposed acceptance requirements, not observed results. Do not treat a passing Python-only test or a static projection check as proof of native runtime, real containment, graceful upgrades or library-wide fidelity.

## 7. Evidence index

| File | Contents |
|---|---|
| [Evidence provenance](evidence/README.md) | Current and historical scope separation |
| [Current source inventory](evidence/current-source-inventory.json) | Original and delivered archive/file hashes, changed paths and Git comparison |
| [Current static checks](evidence/remediated-static-checks.json) | Archive, Git entry and Python AST observations |
| [Current documentation checks](evidence/post-remediation-documentation-checks.json) | Local path and lexical verification |
| [Prior audit inventory](evidence/pre-remediation-source-inventory.json) | Historical exact input archive/file hashes |
| [Earlier source inventory](evidence/source_inventory.json) | Earlier skeleton archive/file hashes |
| [Source provenance](sources.json) | Inherited ledger, previous edition and current exact inputs |
| [Earlier Python gate](evidence/python_gate.txt) | Historical suite output and blocked native gate |
| [Native gate](evidence/native_gate.json) / [generation gate](evidence/generation_gate.json) | Historical tool availability and unrun qualification |
| [Native attempt](evidence/native_attempt.txt) | Historical prerequisite check scope |
| [Static syntax](evidence/static_syntax.json) / [structural checks](evidence/structural_checks.json) | Earlier structure and lexical checks |
| [Assembly checks](evidence/assembly_checks.json) | Earlier source-stage and Python package assembly observations |
| [Review status](evidence/review_status.json) / [documentation checks](evidence/documentation_checks.json) | Earlier scope and verification |

All native and release gates must be re-run on the exact candidate artifacts. Preserve raw logs, input hashes, tool versions and profile selection. An environment blocker is a qualification blocker, not permission to change the invariant or fabricate a passing result.
