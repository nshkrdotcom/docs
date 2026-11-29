# 03 — Generation, deployment and qualification

**Execution update:** this retains the original remediation scope, stimuli and exit criteria. For the remediated working trees, use [current implementation status](../implementation-status.md) and [current interfaces](../current-interfaces.md) before editing source. Descriptions of original defects are baseline findings, not assertions that the same defects were executed on the remediated code. No test IDs are marked passing.

[Plan index](README.md) · [Acceptance matrix](04-acceptance-matrix.md)

## R12 — Generated binding identity and verification (G4; BUILD-01/02, C11)

**Current disposition:** Partial: explicit compiler, ABI, plan encoding and manifest IDs; namespace/inventory, structural and reproducibility paths exist; complete canonical identity and qualification.

**Owners:** B Compiler, Observer and Runtime. **Dependencies:** R01, R05/R06. **Anchors:** `core/snakebridge_compiler/lib/snake_bridge/compiler.ex`, `compiler/{observation,environment}.ex`, `tools/snakebridge_observer/lib/snake_bridge/build.ex`, Runtime `runtime.ex`, `test/compiler_test.exs`, canonical Observer `test/build_test.exs`, `integration/runtime/test/compiler_contract_test.exs`.

- Freeze a canonical documented Plan/input identity encoding and digest version with golden fixtures. Keep compiler identity and generated ABI independent of flat OTP app owner and product release. Distinguish semantic plan/ABI, immutable generation artifact identity, observation provenance and deployment approval. Define which changes require regeneration or only reapproval. Preserve provenance without conflating ordinary path/evidence changes with semantic incompatibility. If using deterministic ETF, specify exact supported term domain/toolchain and qualify compatibility. Avoid repeated hash of same Plan for every emitted definition; compute once. Validate public Plan at emission or explicitly require trusted compiler-produced input.
- Require explicit host-approved namespace and reserved module inventory for published output, including other generations. Detect normalized path/module/export collisions, framework/metadata name collisions and flatten conflicts. Compiler stays pure, never scans host modules. Preserve descriptor/signature facts, literal ordered kwargs/omission and native receiver ABI in generated and dynamic lowering; no duplicate wrapper semantics. Strict required selection, explicit optional omission/stub allowance remain.
- Build immutable new output, manifest last; verification validates schema, digest identity relationships, safe path/module/export shape, exact file inventory and hashes. Separate integrity, offline reproducibility, native export/ABI compatibility, and artifact origin/authorization. A matching manifest plus files is not attestation; allow trusted expected digest or ordinary signed release origin where required. No mutable pointer, hidden compile-time import/install, runtime registry or signing infrastructure mandate.
- Test golden plan/digest across clean roots and supported toolchains, permutations only for semantically unordered facts, ordered changes, collisions, tampered identity/manifest/path, partial output, unknown ABI, trusted expected artifact, offline reproducibility and native generated exports. Existing generated call sites retain compatible semantics across release updates; incompatible semantic changes require explicit ABI discrimination.

**Exit:** G01–G06. Native compiler/Observer tests and offline consumer executed. R14 validates projected artifact identity.

## R13 — Actual environment and approval lifetime (G4; ENV-01, C07/C11)

**Current disposition:** Partial: explicit interpreter/Resolution and import restrictions exist; actual execution evidence, policy snapshot and withdrawal/revocation remain open.

**Owners:** B Env, Observer, composition/Guest launcher, Runtime host policy. **Dependencies:** R03, R05/R08. **Anchors:** `tools/snakebridge_env/lib/snake_bridge/env.ex`, `env/providers.ex`, `apps/snakebridge/lib/snake_bridge/guest.ex`, `tools/snakebridge_observer/lib/snake_bridge/observer.ex`, Runtime `context.ex`/`runtime.ex`, `guides/configuration.md`.

- Preserve explicit Env.Spec/Resolution/Evidence and preparation plan ownership. Interpreter path, desired packages/lock and actual installed/import evidence are different. No implicit install/repair or fallback. Validate manually constructed Resolution as well as ordinary resolver output; enforce unique child-only environment keys, sanitize conflicting ambient `PYTHONPATH`/`PYTHONHOME`, cwd/user-site and module roots as appropriate. Installed isolated launch and controlled bundled assets must import the intended guest/observer; verify actual module/artifact identity or fail, not just path exists. Preserve explicitly authorized workload variables. No host OS config selectors.
- Host-controlled approvals remain generation/current fence and policy snapshot. Structural-only (absence of approval) is not environment certification. Dynamic calls retain separate structural/trust authorization. Match generation-bearing descriptor and requested requirements; reject stale fence or mismatch. On policy/evidence change requiring revocation withdraw affected admission and refresh approvals/contexts; no hidden mutable Context or approval server. Test immutable snapshot meaning and explicit withdrawal. Qualified alternative environments do not require regenerated bindings merely for platform changes; separate reproducible pinning from explicit compatibility approval.
- Observation imports are effectful trusted acquisition, not sandbox or owned Systemd proof. Bounded subprocess output/time and explicit failure records. Do not present process-group stop as verified containment; untrusted observation requires distinct external isolation. Compiler consumes recorded data, no I/O. Test failed imports, descriptor/signature alternatives, supplied stub evidence, and actual module provenance.

**Exit:** E01–E04. Tests in Env, Observer, Runtime and installed/bundled integration paths. Validate actual imports, incompatible environments and approval fencing.

## R14 — Independent artifact publication and compatibility (G4; DCP-01, FAIL-02, BUILD-02, C08/C11/C12)

**Current disposition:** Partial: canonical descriptor comparison and unique source ownership exist; real Weld, guest wheel/sdist and detached consumers remain open.

**Owners:** both release maintainers; B guest packaging. **Dependencies:** R01, R05, R12, R13; runtime verification after G3. **Anchors:** both `build_support/weld.exs`, `scripts/check_projection.exs`, `scripts/verify_weld.sh`; B `scripts/prepare_publication.py`, `scripts/check_consumer.sh`, `scripts/check_hex_consumer.sh`, `python/assemble.py`, `python/pyproject.toml`, `scripts/check_schema.py`.

1. Verify canonical schema/stub relationship at assembly (descriptor comparison or validated canonical input bundle), not two unrelated hashes. Fail mismatch before wheel build. Build actual wheel/sdist from staged canonical guest and channel, exclude Observer; install into clean Python environment, verify installed entry point, versions, actual imports and runtime behavior.
2. Run real Weld on both intended publication stages; isolated adaptation changes only authored sibling dependency in staged Bridge, no source mutation/custom env selector. Verify correct public app IDs, private asset paths, no leaked internal app dependency, duplicate module/task/package, source checkout paths or implicit Python import/generation/install. Verify detached consumers and exact signed Hex candidate artifacts. Native compiler/export checks run in actual projected/consuming environment, not only lexical projection guard.
3. Publish tested compatibility matrix with exact candidate package/wheel identities and contract IDs, supported interpreter/OTP versions, negotiated wire/body/capabilities/semantic/ABI combination, known record readers and exclusions. Same compatible contract may span independent releases. Test compatible newer-host/older-guest and reverse combinations when supported by unchanged tested contracts; otherwise reject before ready. Explicit incompatibility/recovery messages; no unsupported compatibility switch or universal rolling claim. Keep safe deployment order, rollback within tested contract and exclusive custody.

**Exit:** G07–G10, W06/W07, Q01/Q02. Record actual artifacts, hashes, commands and results. No Hex/wheel qualification from staged source assembly alone.

## R15 — Operational vertical slice and fault qualification (G5; C01–C05, C07–C10, C12)

**Current disposition:** Open qualification: run applicable end-to-end operational and failure scenarios after source obligations close.

**Owners:** P runtime/custody, B integration and release. **Dependencies:** R03–R14 for relevant paths.

Use the same public API and real deployment path throughout: explicit resolved environment → configured attached or owned worker → authenticated negotiated session → readiness/warmup → dynamic and generated calls → scopes/handles/cursors → drain/close/retire → recovery/replacement. Test direct and pooled paths, two runtime instances, several workers including heterogeneous capabilities. Local development attachment and remote authenticated attachment do not certify owned containment. Run real Systemd profile on supported isolated host with permissions. Record unknown obligations and operator diagnostics for every failure. Use deterministic injected barriers and real OS failures rather than random sleeps; test barriers must not exist as production feature switches.

Exercise planned rolling update of one member/cohort with compatible contracts while other healthy workers serve: exclude from new selection, existing scope route remains until agreed drain, positive clean handoff or verified replacement, update approval fences, re-admit after readiness. Test incompatible contract fails before readiness; incompatible record preserved, no unsafe overwrite. Recovery of an old record after host version update with same supported format must work. Abrupt loss may conservatively replace; no promise of transparent process/handle survival or zero downtime. Do not add an orchestrator or autoscaling subsystem to exercise this path.

Measure bounded ingress/renewal, queues, time budgets, cleanup/reclamation latency and trace/status redaction under representative load. Test actual host config/secret leak surfaces and constrained service errors. Establish initial support envelope with measured limits, not a performance target invented here. No hidden callback or unbounded mailbox claim. All applicable matrix tests with logs; unexecuted gate cannot be labeled passed.

**Exit:** H/C/W/Q groups complete, deployment sequence and known limits documented. Conditional profiles remain explicit.

## R16 — Scaled Python interoperability program (G5; C06/C08/C11)

**Current disposition:** Open qualification: preserve the candidate cohorts and execute a reproducible supported-domain differential program.

**Owners:** B Runtime/Compiler/Observer and integration; P transport tests. **Dependencies:** R05/R06, R12–R14. **Goal:** demonstrate actual semantic fidelity with real libraries, not simply a large number of superficial calls.

### Harness design

- Establish a native Python oracle and invoke the same case through direct guest, actual BEAM/gRPC dynamic API and generated wrappers where applicable. Use pinned environment manifests and record exact library/Python/ABI/host/device versions, seed, execution profile, inputs, outcome and error facts. Native comparison is in the same environment/seed; compare normalized semantic observations, not repr strings or object addresses. Keep guest/transport faults separate from library unsupported features.
- Case records declare operation, inputs, expected type/value/identity properties, result policy, scope/cleanup, supported/unsupported classification, comparator and environment. Run property-based/fuzz vectors for bounded nested values, insertion order and edge types; use minimized failing fixtures. For arbitrary references test semantic identity through `is`, mutations and materialized observations, not copied object identity. Test errors/omission/defaults and receiver binding, not just return values.
- Exact comparator for ordering, names, types, booleans, integers, bytes/text, discrete shapes and error class/semantic state. For numerical operations: dtype/device/library-specific `rtol`/`atol`, NaN and infinity masks, signed zero where meaningful, shape/dtype/stride/alias assertions; compare exact transport bits when pure codec roundtrip demands it. Justify tolerances per case against native algorithm variability; no global tolerance hiding lossy conversion. For stochastic ML use explicit seeds and meaningful invariants or measured distributions with documented methodology. CPU baseline; GPU qualification only on available approved hardware, explicit skip reason otherwise.

### Initial candidate library cohorts (selection proposal; not a compatibility claim)

| Cohort | Representative packages / Python surfaces | Required semantics to exercise |
|---|---|---|
| Standard language/runtime | builtins, collections, itertools, decimal, datetime, pathlib, contextlib | ordered dict/kwargs, key semantics, precision/timezones, descriptors, iterators, context lifecycle, explicit unsupported type/domain |
| Scientific/numerical | NumPy, SciPy | scalar types, arrays, shape/dtype, noncontiguous views, signed zero/NaN/Inf, complex/domain limits, errors, copy/ref/materialize |
| Tabular/data | pandas, Polars, PyArrow | column/index order and dtypes, null vs NaN, categorical/timezone, record/iterator, reference vs copy, explicit unsupported conversions |
| ML/statistical | scikit-learn, PyTorch; optional TensorFlow/JAX where deployment supports | fit/predict state, estimator/descriptor, device/dtype, model identity, large values, exception and lifetime; GPU optional separately |
| General ecosystem | Pillow, Pydantic, HTTP/data fixtures without external credentials | binary data and image types, class/static/native descriptors, validation errors, kwargs/defaults, context-manager close and side effects on isolated fixtures |

Start with representative supported operations and classify coverage for each library/version, then expand breadth and stress. Don't claim the initial bounded tagged-value profile copies tensors/arrays that require future specialized data planes; reference/materialization or explicit unsupported result is correct where documented. Tests should drive support additions inside existing Bridge semantic boundaries, not neutral Core or a universal tensor IR. No implicit package installation during tests/compile: prepare environments explicitly; optional/heavy environments separate from quick checks.

### Execution tiers and report

- PR: shared canonical vectors, minimal stdlib/native API differential cases, focused regressions for changed code; deterministic and bounded. Run native and Python paths.
- Integration: broader real-library matrix for selected pinned environments, generated and dynamic calls, scoped state, cursor/cleanup and deliberate failures. Capture full per-case outcomes, unsupported/xfail reason and link to issue; distinguish environment missing from genuine semantic mismatch.
- Release/periodic extended: full supported-version matrix and larger randomized/stress cases, repeated resource creation/release, long-running model state, bounded payloads, recovery and deployment artifact form. Compare resource growth/latency and semantics to baseline; record regression thresholds derived from measurements, not invented universal tolerances.

Exit report shows totals by library/version/feature and exact/matched-tolerance/explicit-unsupported/fail/skipped, minimized discrepancy and fixture, profile and environment. A claim of support requires executed positive and negative coverage at that combination. All baseline defects fixed; no silent lossy path or unexplained regression in supported domain. Broader coverage is ongoing feature buildout after this initial qualification, not a prerequisite for implementing every Python package.

**Exit:** Q03/Q06–Q09 and Y/W matrices. Publish initial supported semantic capability matrix and exclusions; add future library cases under retained feature plan without redefining wire/ownership contracts.
