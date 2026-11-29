# Evidence, qualification and review

## 1. Scope and status

This record is tied to `snakepit-final-architecture-skeleton.zip` and `snakebridge-final-architecture-skeleton.zip`, not to the original RFC commits alone. The input Git snapshots were based on `3d1129ab241ea0bdd7d2fbeeab321eea83b0ae7f` (Pit) and `dc49d6332a9832341e36facb0497fe4f6f4463f0` (Bridge); the revised ZIPs are subsequent source trees, not claims of new Git commit IDs. `evidence/source_inventory.json` hashes every archived file and records whole-archive identities. The architecture bundle contains documentation and evidence only, not replacement source files or a duplicate implementation-phase plan.

**Architecture contracts are selected; native execution is unqualified.** No release-readiness conclusion is implied. Verification tests demonstrate a contract only when actually executed; authored fixture existence and lexical inspection are not substitutes. Expected implementation-phase functionality is not a missing architecture requirement. The revised skeletons were not modified during this documentation refresh.

## 2. Fresh checks on the delivered snapshots

| Check | Observed result | Meaning |
| --- | --- | --- |
| Python semantic guest | **18 passed** | Includes refusal of awaitables, result policies/materialization, cursor value/frame failure and constrained-service cases |
| Python channel, wire and lease | **11 passed** | Includes both live TCP gRPC Python tests |
| Python observer | **7 passed** | Includes native method-descriptor regression |
| Python suite | **36 passed, no skips** | Ran from extracted revised archives |
| `scripts/check_python.sh` overall | Exit 2 | All suites passed; subsequent native toolchain check blocked the wrapper |
| Python AST and shell syntax | 27 Python files, 11 shell scripts; passed | Static syntax checks only |
| Archive source inventory | 92 Pit + 114 Bridge files; CRC and per-file hashes | 206 archived files, 14 Mix files |
| Explicit publication staging | Created and reused in disposable copy; correct public dependency substitution; authored Runtime declaration unchanged | Source adaptation only, no actual Weld run |
| Independent guest assembly | Created self-contained source staging tree with two packages, recipe, license, schema identity | Assembly only, not wheel/sdist build or installation |
| Native toolchain source profile | Blocked, exit 2 | Erlang, Elixir and Mix unavailable |
| Native schema generation profile | Blocked, exit 2 | Native tools, protoc, protoc-gen-elixir and grpc_tools unavailable |

Python version 3.13.5, grpcio 1.80.0 and protobuf 6.33.6 were available. The Python distribution declares grpcio 1.85.4 and protobuf 7.36.2; the run does not qualify those exact pins. The live TCP tests are Python-client-to-Python-server, not BEAM client proof. No fabricated Mix lock resolution, ExDoc success, projected archive, release or installed guest result is reported.

The raw run output, toolchain reports, syntax and structure checks, assembly observations and file hashes are under `evidence/`. The documentation check is lexical/link verification; Mermaid was reviewed as source, not rendered by a renderer.

## 3. Source-to-contract inspection anchors

| Contract | Revised source path or symbol | Evidence boundary |
| --- | --- | --- |
| Neutral suitability and observation | Pit Core `eligibility.ex`, `requirements.ex`, `executor.ex`, `service.ex` | Bounded exact/nested-map matching, optional observation ports; native execution unrun |
| Eligibility and safe reselection | Pit `core/snakepit_pool/lib/snakepit/{pool.ex,pool/model.ex}` | Structural token/source monitoring and filtered policy candidates; native race behavior unrun |
| Binding loss | Pit gRPC `session.ex`, `binding.ex`, `codec.ex`, Worker `endpoint.ex` | Local hello and loss notifications, existing wire identity; native lease/endpoint integration unrun |
| Warmup and drain | Worker `endpoint.ex`, Pool `exclude_member/2` | Administrative readiness and cleanup-preserving exclusion contracts; real workload behavior unrun |
| Restart-stable composition | Pit `runtime.ex`, `executor.ex`, `snakepit.ex`; Bridge `context.ex` | Symbolic reference and local options propagation; native restart fixture execution unrun |
| Custody/store | Worker `lifecycle.ex`, `systemd.ex`, `owned.ex` | Durable intent, store namespaces and authority predicate; real Systemd reclamation unrun |
| Environment | Bridge `tools/snakebridge_env/lib/snake_bridge/env.ex`, `env/providers.ex` | Existing/uv/venv resolution and explicit preparation plans, generation/fence approval; native behavior unrun |
| Guest trust and semantics | Bridge `core/snakebridge_runtime/priv/python/snakebridge_guest/{guest,router,values}.py` | Direct tests exercise semantic subset, no claim of complete authorization audit |
| Independent guest deployment | Bridge `python/assemble.py`, `python/pyproject.toml`, composition `guest.ex` | Source assembly checked; actual package build/install and Elixir launch unrun |
| Observer/Compiler | Bridge `tools/snakebridge_observer/`, `core/snakebridge_compiler/` | Observations tested in Python; Plan/emission/verification native path unrun |
| Explicit configuration | Both configuration guides, Bridge `scripts/prepare_publication.py`, `check_runtime.sh` | Targeted scan of process-env use; explicit stage exercised |
| Public composition | Both `build_support/weld.exs`, `scripts/check_projection.exs`, Bridge integration fixtures | Actual projection and downstream consumer qualification unrun |

Repository-relative references use the revised source layout. A source anchor names the intended mechanism, not an assertion of complete correctness across all races or malformed inputs.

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

## 6. Selected architecture versus minimal source implementation

The architecture sets boundaries now while letting ordinary capabilities be built in the implementation phase. Current source implements minimal seams, not every richer behavior discussed during the review:

| Selected boundary | Current minimal realization / limitation |
| --- | --- |
| Environment preparation | `:existing` resolution and uv/venv explicit command plans; no complete package installer/doctor or hardware policy |
| Host compatibility | Optional `generation_approvals` on Context for generation-bearing invocations; dynamic calls and ordinary resource/cursor controls have their own semantics. Absence of approval policy is structural-only, not certification. Host refresh policy and stronger attestation are integration work. |
| Named guest adapters | `GuestAdapter` minimal `namespaces/prepare/invoke` seam and copied result path; richer initialization/application-state helpers and constrained handle policy are not implemented by that seam alone |
| Awaitables | Refuses awaitables; closes safe created coroutine from a known coroutine function; does not claim cancellation of arbitrary or externally owned activities |
| Observation acquisition | Runtime observation plus normalized supplied evidence/failure records; full `.pyi`/docs providers and diagnostic stub emission are not present |
| Generation planning | `:strict`/`:omit`, explicit stub allowance, `namespace`/`reserved_modules` options, deterministic Plan; richer discovery and host inventory acquisition remain explicit implementation work |
| Recovery authority | Deployment-enforced exclusivity and optional predicate/explicit loss notification, not native kernel lock or automatic continuous fencing; Systemd user-manager support is conditional |
| Pool/drain | Static topology, selection exclusion and drain initiation; no full dynamic cohort/autoscaling subsystem |
| Telemetry | Injected synchronous sinks, initial events; complete spans/exporters and operational metrics are not implied |
| Public products | Explicit real Weld wrappers and staging, not qualified Hex artifacts |

The separate implementation-phase plan records the remaining legacy feature recovery, additional capabilities and optional profiles. None of those detailed migration steps is duplicated here. The architecture remains the authority for how future work is integrated.

## 7. Evidence index

| File | Contents |
| --- | --- |
| [Source inventory](evidence/source_inventory.json) | Exact revised archive/file sizes and SHA-256 hashes |
| [Source provenance](sources.json) | Historical and current review input records, with inherited versus refreshed hash status |
| [Python gate](evidence/python_gate.txt) | Fresh suite output and blocked final native gate |
| [Native gate](evidence/native_gate.json) / [generation gate](evidence/generation_gate.json) | Tool availability and explicitly unrun qualification |
| [Native attempt](evidence/native_attempt.txt) | Fresh prerequisite check scope |
| [Static syntax](evidence/static_syntax.json) / [structural checks](evidence/structural_checks.json) | Archive structure and lexical checks, not compilation |
| [Assembly checks](evidence/assembly_checks.json) | Source-stage and Python package assembly observations |
| [Review status](evidence/review_status.json) | Scope, limitations and observed results |
| [Documentation checks](evidence/documentation_checks.json) | Local links, fence counts and inherited provenance checks |
