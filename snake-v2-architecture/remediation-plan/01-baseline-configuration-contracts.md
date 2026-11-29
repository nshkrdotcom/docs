# 01 — Baseline, configuration and contract foundations

**Execution update:** this retains the original remediation scope, stimuli and exit criteria. For the remediated working trees, use [current implementation status](../implementation-status.md) and [current interfaces](../current-interfaces.md) before editing source. Descriptions of original defects are baseline findings, not assertions that the same defects were executed on the remediated code. No test IDs are marked passing.

[Plan index](README.md) · [Acceptance matrix](04-acceptance-matrix.md)

Paths beginning P are relative to the Snakepit ZIP root; B to SnakeBridge. Tests named below are required cases, not existing test names unless a path is given. Preserve existing interfaces where compatible; this is pre-publication work, so fix contracts deliberately rather than introducing legacy facades.

## R00 — Baseline reproduction and development environment (G0)

**Current disposition:** Open qualification; use exact delivered hashes, not the prior audit hashes. All commands below are future qualification work, not performed in this edition.

**Owners:** both repository maintainers. **Deliverable:** verified clean development workspace and reproducible failure record.

1. Extract or check out exact source versions in sibling `snakepit` and `snakebridge` directories. Keep original archives immutable. Confirm whole ZIP hashes against architecture `evidence/current-source-inventory.json`; record actual working commits and diffs. Exclude `.git` and generated caches from source hash comparison, not authored files. The original `*-215357.zip` inputs contain 92 Pit and 123 Bridge non-Git files; the remediated archives contain 93 and 114 respectively. Keep the two baselines distinct.
2. Provision actual documented Erlang/OTP, Elixir, Mix, protoc/plugins, Python/packaging dependencies and pinned Weld using repository toolchain checks; preserve dependency lock resolution logs. No custom environment flags for dependency substitution. Run both `scripts/check.sh`; B `scripts/check_python.sh`, `scripts/check_schema.sh ../snakepit`, and `scripts/check_runtime.sh` on a supported test host. Capture versions, commands, exit status, full logs. Do not substitute a passing Python subset for native compilation.
3. The historical probe `../evidence/current-audit/reproduce.py` asserts defects on its exact older baseline; use it only for baseline reproduction where that input is available. On the delivered archives, write or run desired-behavior regressions under R06–R08 instead. Capture import locations. For native static traces use deterministic fixture barriers in R09–R11. Keep audit output as historical evidence, not green tests.
4. Record unavailable prerequisites separately from genuine compile/test failures. Obtain authorized isolated real Systemd test host and real artifact registry/packaging environment for later gates. Do not run host-control tests on production units.

**Exit:** B00/B01 evidence exists. Native work cannot be certified until toolchain works; source cleanup and contract work may continue with explicit gate status.

## R01 — Remove duplicate Observer ownership (G0; DCP-01, C12)

**Current disposition:** Source mechanism present: composition duplicates removed and canonical Observer changed; check isolated and projected ownership, stale references and wheel exclusion.

**Owner:** B Observer. **Anchors:** `apps/snakebridge/lib/snake_bridge/build.ex`, `tools/snakebridge_observer/lib/snake_bridge/build.ex`, both `lib/mix/tasks/snakebridge.{generate,check}.ex`, both `priv/python/snakebridge_observe/`, corresponding tests, `scripts/check_python.sh`, `scripts/check_boundaries.exs`, `build_support/weld.exs`.

- Compare differing implementations and recover useful changes into the canonical `tools/snakebridge_observer` tree. Do not blindly delete newer behavior or retain a composition facade. Delete duplicate composition Build/task/Python observer files and redundant unit tests; keep only integration coverage in composition where relevant.
- Update task discovery/import roots and asset mapping. Ensure isolated Observer depends on Env and Compiler only, and resolves its own Elixir module and Python package. Composition still owns the guest channel/launch, not observation.
- Extend existing boundary/projection guard to detect multiple authored Elixir module/task definitions, duplicate Python package roots and conflicting flattened paths, allowing only intentional test fixtures. No reliance on compile/import precedence.
- Run Observer tests alone and combined, record `snakebridge_observe.__file__` and native module source, then real flat output in R14. Verify guest wheel excludes observation/tooling. Refresh source inventory only after correction, not as substitute for correction.

**Exit:** S01, S02; one module/task/package owner. Small subtractive change, independent of wire work.

## R02 — Configuration and authority inventory (G0; C07, DCP-02)

**Current disposition:** Partial: selected defaults and owners are documented in configuration.md; exhaustive inventory and authority lifetime audit remain open.

**Owners:** both composition maintainers with leaf owners. **Anchors:** both `guides/configuration.md`, P `core/snakepit/lib/snakepit/{runtime,executor}.ex`, Worker Endpoint/Lifecycle/Systemd, Pool/Model, gRPC Session/config; B Runtime Context, Env/providers, compiler, Observer, Guest profile, channel `__main__.py`.

Build a checked-in configuration reference in each repository, grouped by owner, not by every code callsite. Inventory each public key, owner, default, unit/type, required/optional/nullable, allowed range, source precedence, inheritance/merge behavior, lifetime, redaction, actual consumer and compatibility constraint. Include implicit defaults in struct definitions and Python CLI; scan `Keyword.get`, `Keyword.get_lazy`, `Map.get`, `Application.get_env`, `System.get_env`, `os.environ`, argparse defaults and build scripts. Distinguish derived internal state from user settings. Trace authority ownership of every mutable state touched by R03–R14; preserve one owner. Keep source graph unchanged.

Baseline examples to reconcile (actual uploaded code, not proposed new defaults): Pit repeated `budget_ms: 5_000` in Executor/Pool/Endpoint versus Bridge Context `30_000`; Pit Endpoint `max_scopes: 1_024`, `max_budget_ms: 86_400_000`, warmup/drain 30,000 ms; Pool Model `max_queue: 128`, `max_active` derived from workers; provider `max_records: 1_024`, reconcile 60,000 ms; channel CLI session TTL 30,000 ms, max frame 8,388,608, concurrency 32; Observer timeout 10,000 ms, max output 1,048,576. These are candidates to retain where sound. Inspect actual host gRPC constraints and negotiated ceilings before freezing values. Same semantic default has one owner; different API conveniences may differ deliberately. Do not normalize values simply for uniformity.

**Exit:** S03 inventory reviewed against actual code, no setting unowned or ambiguous. Define the selected conventions in R03 before introducing new policy options.

## R03 — Standardized config resolution (G1; C07)

**Current disposition:** Partial: Request, gRPC, Context, Guest and Build validation improved; centralized owning definitions, precedence, isolation and diagnostics remain open.

**Owner:** each product composition and existing component owners. **Dependencies:** R02. **Contract:** architecture `configuration.md`.

- Implement a canonical pure owning resolver/validated structure for each config domain, reusing existing structs as appropriate. A small product-level `Config` entry/index may compose leaf definitions; do not make leaf projects depend on composition. Use same conventions in both products. Required explicit fields must be provided. Validate unknown/duplicate keys, absence versus nil, limits and cross-field compatibility. Validate entire topology before startup effects. Leaf direct entry and composition entry share definitions. Keep function-call inputs, runtime options, build options and deployment facts distinct.
- Resolve defaults once, documented parent/field-specific explicit overrides, then derived values/effective ceilings. No generic deep merge. Per-call options cannot weaken instance trust, authority, approval or bounds. Forward resolved config down to child components and Python launch, enforce remote side validation/negotiation. Fix repeated hidden reads without turning every internal option into a public knob. No global application env, custom environment flags, config server or schema framework.
- Test per-instance isolation, explicit nil, bad types, duplicate options, unknown options, nested override, invalid combinations, sensitive redaction, genuine host dependency limit interaction. Actual owner policies (replacement after uncertainty, publication retirement, retry-safe cleanup) are introduced only with implementation; do not add `:ledger`, `:migrate_any`, `:recover_unsafe`, or any not-supported option. Explicit unsupported profiles fail at owning boundary.
- Add safe inspect/status diagnostics; redact credentials, payloads, environment secrets, raw handles and command output. Record only relevant identifiers/limits and cause. Ensure CLI and installed guest can validate independently.

**Exit:** S03–S06. Update both guides with actual examples and the same precedence rules. Product defaults accessible and testable without boot.

## R04 — Neutral request, selection, settlement and diagnostics (G1; FAIL-03/04/05, DCP-02, C09/C12)

**Current disposition:** Partial: Request.resource, correlation and capability-aware candidate filtering exist; complete settlement, deadline, rejection and control/diagnostic consistency.

**Owners:** P Core, Endpoint, Pool; B Runtime lowering. **Anchors:** P `core/snakepit_core/lib/snakepit/core/{request,attempt,outcome,requirements,eligibility}.ex`, `core/snakepit/lib/snakepit/executor.ex`, `core/snakepit_pool/lib/snakepit/{pool.ex,pool/model.ex}`, `core/snakepit_worker/lib/snakepit/worker/endpoint.ex`; B `core/snakebridge_runtime/lib/snake_bridge/{context,runtime,python}.ex`.

1. Keep pure neutral Request construction shared across semantically equivalent direct and pool resource paths. Runtime generates explicit parent trace, fresh invocation and selection spans; original request/semantic attempt correlation survives positively rejected routing choices. Distinct route observations do not become duplicate executed attempts. Preserve local resolver options and original owner; never use PID as remote credential. Budget is remaining duration, not reset per hop.
2. Derive required operation namespace from request in structural filtering; keep Python facts in semantic lowering. Endpoint checks actual current facts again. Distinguish unsupported/missing/temporarily unobserved from ready; remote missing facts fail closed. Preserve explicit trusted local observation-less custom Service seam. Document safe routing-rejection set, no scoped or uncertain reselection. Verify `Outcome.valid_for?` correlation before normalize; no accepting wrong peer result by overwriting worker identity.
3. Define stable classification for pre-dispatch rejection, completed semantic result/error, possible dispatch unknown. Separate caller delivery and cleanup from physical truth. Reserve bounded terminal error form for post-dispatch encode errors; if cannot prove terminal, unknown. Known cleanup counts are known obligations, not heap census; no generic result cache or dedup ledger.
4. Simplify duplicate Pool job/task indices as invariant-owned data (update together in a pure transition or use a single canonical index where efficient). Keep actual task supervision. Test stale subscription source/token/sequence, no busy chatter, owner death, deadline once, bounded queue/active count, heterogeneous operation support. Preserve no per-call ack for copied scalar results.
5. Add fresh causal spans, redacted diagnostics and control-plane progress constraints; keep synchronous Telemetry, no reporter process. A callback cannot grant admission. B constrained services must not leak exception repr; trusted opt-in debug bounded. Document accepted-job versus ingress/mailbox limits truthfully.

**Exit:** N01–N06, Q04/Q05. R09 applies the settlement/publication semantics to real race paths.

## R05 — Wire and version contract (G1; FAIL-02/05, C08)

**Current disposition:** Partial: frame protocol 1/body 2 and bounded wire changes are coordinated; shared vectors, malformed-input symmetry and real interop remain open.

**Owners:** P Core/gRPC, B channel and Runtime; canonical proto stays P. **Anchors:** P `extensions/snakepit_grpc/lib/snakepit/grpc/{codec,binding,session}.ex`, Core `value.ex`, `handle.ex`, scope/outcome modules; B `apps/snakebridge/priv/python/snakebridge_channel/{wire,lease,server}.py`; `scripts/check_schema.py`, `scripts/schema_vectors.exs`, `python/assemble.py`.

- Freeze a documented contract table for frame, tagged-body semantics, capability schema, semantic namespaces and generated ABI. Reuse existing discriminators when sufficient; add explicit version/profile only for meaningful incompatible interpretation. Exact known contract combination initially; compatible release version changes do not change contract by default. Hello authenticates and negotiates before ready, not after first call. Separate transport limits from semantic and host policy limits.
- Specify canonical neutral map key domain and literal-map/tag escape; closed handle/scope/authority correlation fields; exact tag fields; unknown extension behavior; duplicate JSON keys; text/bytes/base64; signed decimal integers and bounded digits before expensive conversion; finite/nonfinite float and signed-zero policy; structural integer ranges, depth/frame/TTL/budget limits. Preserve supported precision; reject outside domain explicitly. Validate BEAM maps vs structs and malformed resource fields symmetrically. No implicit acceptance of extras in Elixir pattern matches if Python rejects.
- Extend existing schema vector surface to a single maintained conformance corpus consumed independently by both implementations. Positive/negative expected normalized semantics and canonical bytes only where bytes are contractual. Include R06 ordered Python extension and kwargs representation; semantic types remain Bridge-owned. Wrong identity/fence or malformed terminal after possible dispatch is unknown; negotiation mismatch rejects before ready. Verify actual descriptors from canonical schema used by wheel assembly (R14), not independent hashes alone.
- Test bounded decode CPU/memory and ingress under load; ensure renew/close/control progress using existing channel owner, reserved capacity or bounded admission as needed. Do not add general scheduler. Authentication/TLS and appropriate trusted network assumptions required. Add redacted error/status vectors.

**Exit:** W01–W08 plus native codec tests and actual BEAM↔Python integration after R06–R09. No proto/schema/body compatibility claim from descriptor equality alone.
