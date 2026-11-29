# Remediated skeletons — implementation status and remaining work

[Architecture](README.md) · [Configuration](configuration.md) · [Evolution contracts](evolution-contracts.md) · [Validation](validation.md) · [Remediation backlog](remediation-plan/README.md)

**Review baseline:** `snakepit-remediated.zip` and `snakebridge-remediated.zip`, the working-tree deliverables from the preceding implementation pass. These are not new releases or new commits. The owner-adjudicated decisions D-01–D-15 and requirements C01–C12 are still normative; do not infer a new owner ruling from an implementation choice. This document reports the observed source mechanisms, remaining source obligations and qualification separately. The exact original and delivered hashes, changed paths and Git preservation checks are in [current-source-inventory.json](evidence/current-source-inventory.json). Earlier audit logs are historical.

## 1. Status language and exit policy

| Status | Meaning |
|---|---|
| Mechanism present | The relevant source path exists and expresses a meaningful correction. Does not imply complete behavior or executed validation. |
| Partial | A correction exists but a required boundary, alternative, failure path or consistency obligation remains open. |
| Open | A required skeleton or qualification obligation has not been established. |
| Conditional | A later capability is legitimate but not an initial supported profile; no fake switches or placeholder subsystem. |

Every gate remains **unqualified**. Source changes do not establish native compilation, Systemd behavior, interoperability or release readiness. An initial mechanism may be correct as a conservative subset; a missing mandatory safety invariant is not a permissible feature deferral. Do not close a work package by checking off its files alone.

## 2. Contract-by-contract reconciliation

The short Pit and Bridge source anchors below are expanded in [Current interfaces](current-interfaces.md). R numbers are the original remediation packages, not new feature IDs. All required acceptance tests remain in the [matrix](remediation-plan/04-acceptance-matrix.md).

| Requirement | Source-level status and observed mechanism | Remaining skeleton / acceptance work |
|---|---|---|
| C01 Incarnation recovery (R08/R09/R10) | **Partial.** Bridge `Lease` retains `_unsafe` after expiry, active or uncertain close and failed cleanup; `open` refuses retired incarnation. Pit gRPC abandonment stops renewal without claiming clean close. Endpoint quarantines unknown outcomes; owned pair replacement is lifecycle-mediated. | Prove abrupt Endpoint/Registry/Session/Pool loss, clean voluntary handoff, loss during terminal send and stale events. Make neutral alternate-binding abandonment semantics fail closed; never treat an optional callback's absence or a new authority epoch as clean proof. Same-incarnation recovery beyond proven clean handoff remains conditional. |
| C02 Publication (R04/R09) | **Partial.** `Core.Publication` carries owner, result and local confirmation closure. Endpoint tracks pending publication, caller monitor and original deadline; Pool forwards instead of acknowledging on behalf of owner. Guest commits staged exports after whole-frame validation. | Audit all direct, pooled, custom executor and nested handle results; deterministic deadline, task and caller races, confirm-response loss, post-settlement transport loss and resource-only cleanup. Preserve known completion separately from uncertain consumer delivery. No ledger needed for initial retirement. |
| C03 Cleanup (R07/R08) | **Partial.** Guest revokes handle use before iterator finalizer; failure sets `cleanup_failed`, retains unresolved object and prevents implicit repeated finalization. Lease failure remains quarantined. | Explicit bounded retry-safe cleanup for a genuinely retry-safe operation where supported; no generic user-finalizer retry. Verify scope close, cursor exhaustion, error/late frame, owner death and physical destruction distinguish failure history and actual reclamation. |
| C04 Owned peer relation (R10) | **Mechanism present.** Lifecycle creates fresh secret; Systemd provisions a unit credential; channel Hello proves possession by HMAC over fresh claim and fenced identity; host verifies before readiness/claim. | Verify actual system manager credential custody and process identity, misdirected endpoints, wrong/reused credentials, manager jobs, descendants and loss of authority. Do not infer kernel containment from HMAC alone. Review command failure and launch-secret redaction. |
| C05 Persistent custody (R11/R15) | **Partial.** Systemd intent format and identity algorithm explicit; private pending file, sync, non-overwriting link, directory sync; known-version bounded decoding and positive absence before retirement. Original intent facts are recorded. | Demonstrate crash ordering, exact original record adoption/reconstruction and compatible-release recovery, fail-closed unknown records and directory/authority replacement. Record-derived identity currently depends on the supported algorithm/reconstructed plan; do not promise arbitrary migration. |
| C06 Python fidelity (R06/R07/R12/R16) | **Partial.** `python/dict` extension contains ordered key/value pairs; ordered keyword pair input preserved, duplicates rejected. Awaitables, async iterables and futures refused; managed cursor handles cannot be ordinary reflective receivers or nested arguments. | Confirm numeric/type domains, alias/cycle semantics, map convenience versus ordered input, key equality/hash behavior, negative vectors and managed activity across every invocation path. Raw trusted effects cannot imply managed quiescence. Differential library qualification remains unrun. |
| C07 Configuration (R02/R03/R13) | **Partial.** Request budget owner consolidated; gRPC and Guest bounds, explicit interpreter/Resolution, Context and publication option validation strengthened. | Complete owning-schema inventory and product entry surfaces; unify repeated CLI/default values, duplicate/unknown/nil validation, per-instance policy and immutable approval snapshot identity; validate topology before effects; audit secrets, status and override constraints. |
| C08 Wire and compatibility (R05/R06/R14) | **Partial.** `Frame.protocol=1`, `snakepit.body/2` in Hello, ABI namespace `snakebridge.python/2`; bounded value/JSON paths and exact configured lease/frame agreement. Assembly checks canonical descriptor and RPC mapping. | Complete symmetric structural/semantic validation and shared negative corpus, malformed field/duplicate/depth/number and settlement checks; actual descriptor regeneration and native gRPC tests; compatibility evidence for independent distribution versions. |
| C09 Routing, identity, control progress (R04/R05/R09/R15) | **Partial.** Request resource constructor and stable IDs; Pool filters operation namespace and requirements; correlated outcomes checked; fresh span derived at Runtime. | Audit non-observing/custom executor behavior, rejection classes, controls during drain, deadline consumption at every boundary, task transitions and host/guest structural limits. Diagnostic redaction and meaningful unknown/known distinctions must hold under races. |
| C10 Drain and desired state (R09/R11/R15) | **Partial.** Existing structural exclusion and resource affinity remain; Endpoint blocks new work while pending publication and accounts for cleanup. | Complete restart/withdrawal policy, old session and ownerless cleanup routes, bounded control progress during drain, direct/pooled races, topology and custody failure reapplication. No scope migration. |
| C11 Generation, Env and artifacts (R12–R14/R16) | **Partial.** Compiler/ABI/Plan encoding identities explicit; Build requires namespace/inventory and records hashes; `verify_reproducibility` reconstructs output. Explicit isolated bundled/installed launch and descriptor checks exist. | Complete canonical identity coverage and pinned compatibility, actual interpreter/import/environment evidence and immutable approval identity/revocation on withdrawal, structural versus reproducibility/authenticity distinctions, detached products and differential tests. |
| C12 Ownership and simplicity (R01/R04/R14/R15) | **Mechanism present, residual audit open.** Observer/Build/generate task and observer Python assets now under Observer only. Existing component graph retained; no added process/ledger for config or publication. | Native boundary/project/flat product verification and stale reference audit; finish duplicated defaults and diagnostics. Keep Observer assets out of guest wheel; do not introduce a separate public ABI app. |

## 3. Work package disposition (next execution baseline)

| Package | Status | Next source or evidence action |
|---|---|---|
| R00 Baseline | Open qualification | Use the exact delivered hashes as baseline; run existing source, Python and native gates only in approved environment. Preserve old logs and reproduce regressions as desired behavior tests. |
| R01 Ownership | Mechanism present | Verify one Build/task/asset source in authored and projected products; check offline and detached build consumers. |
| R02 Inventory | Partial | Finish config and authority inventory, including all defaults, effective bounds and restart owners. |
| R03 Config | Partial | Owner resolvers and normalized product entry surfaces; explicit host/guest values; immutable policy and redaction. |
| R04 Neutral contracts | Partial | Correlation, routing, constructor and telemetry consistency; finish all operation paths. |
| R05 Wire | Partial | Shared structural corpus and compatibility proof for body/2, independent from frame/protobuf version. |
| R06 Semantic ABI | Partial | Verify ordered values and kwargs, nested managed activity, identity/value policy and unsupported behavior end to end. |
| R07 Cleanup | Partial | Monotonic revocation, retry-safe narrow path, distinct evidence of cleanup versus destruction. |
| R08 Incarnation | Partial | Clean close versus abandonment, peer-side retention, restart proof and retired-incarnation acceptance. |
| R09 Publication/OTP | Partial | Deterministic faults at every handoff, proxy/owner/endpoint loss and deadline transition. |
| R10 Peer proof | Mechanism present | Actual Systemd-bound credential and wrong-peer/fenced recovery tests, not just HMAC unit tests. |
| R11 Custody | Partial | Crash boundaries, stable record-derived identity, compatibility and retirement under authority loss. |
| R12 Generation | Partial | Canonical Plan/input identity and immutable manifests; source verification versus pinned provenance. |
| R13 Environment | Partial | Actual execution evidence and approval snapshot/revocation, explicit distribution/import constraints. |
| R14 Artifacts | Partial | Canonical descriptor check, real Weld, wheel/sdist, installed and detached consumers. |
| R15 Operational slice | Open qualification | Native local/remote/owned and fault/deadline/diagnostic/upgrade cases, after source gaps resolved. |
| R16 Differential | Open qualification | Versioned supported-domain library cohorts, reproducible native Python comparison and failure reports. |

## 4. Prioritized remaining source work

These are implementation obligations, not new architecture decisions. Use the original R packages as acceptance scope; no gate has been declared complete.

1. **Safety critical:** complete publication/settlement races (R09), neutral abandonment and clean handoff (R08), monotonic cleanup (R07), owned authority and record invariants (R10/R11). Do not weaken the guest-side unsafe fence to make reconnect tests pass. Make time budgets monotonic, and preserve physical and observer facts independently.
2. **Configuration and wire:** finish R02–R05 owner/default inventory, entry-point validation, diagnostic policy, cross-language limits and vectors. Work on these in parallel with deterministic safety fixtures; coordinate any semantic wire changes on both sides.
3. **Python and generation:** finish R06 supported semantics and R12–R14 identity, environment and distribution boundaries. A map with no insertion-order information is not an ordered Python input. Environment resolution is not attestation; generated file integrity is not authenticity or deployment approval.
4. **Qualification:** run R00, R15/R16 in a native environment as prerequisites permit. Do not treat the current Python AST parse or old test logs as passing current tests. Run the independent release gates before declaring public products supported.

## 5. Deliberate scope exclusions

Verified same-incarnation recovery of uncertain arbitrary effects, durable/granular publication lookup, durable job acceptance, automated custody migrations, raw detached/concurrent managed activity, callbacks, push or bidirectional streams, alternate data planes and distributed BEAM authority remain conditional extensions. They require actual proof contracts, not unimplemented flags. The initial clean handoff and bounded explicit retry-safe cleanup obligations are not equivalent to those broader features; retain their narrow acceptance criteria. Default replacement, retirement and no arbitrary replay remain normative.

The implementation-phase feature backlog remains in [implementation-plan](implementation-plan/README.md). Its feature work is distinct from source remediation and qualification.
