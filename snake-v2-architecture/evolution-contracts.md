# Lifetime, recovery and compatibility contracts

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


[Architecture](README.md) · [Architecture contracts](decisions.md) · [Configuration](configuration.md)

This document defines recovery, resource publication, cleanup, durable custody and compatibility across supported execution profiles. The initial policies are conservative; stronger guarantees require positive evidence and a separately qualified profile.

## 1. Incarnation recovery and handoff

A worker ID is a logical routing name; an incarnation identifies one foreign execution lifetime; a session is a leased permission to use it; an Endpoint epoch fences local routes. All four are independent. A fresh epoch/lease is not proof of a fresh or recovered execution lifetime.

| State / event | Consequence |
|---|---|
| Verified fresh launch or trusted attached fresh incarnation | Establish authenticated identity, capabilities, lease and readiness; perform configured warmup as required. |
| Healthy voluntary drain and handoff | Stop new work, finish admitted work, positively resolve resources/activities, fence old lease, and establish authorized clean handoff at guest. New session/epoch may reuse incarnation; do not revive old tokens. |
| Loss with possible dispatch, failed cleanup, abandoned publication or unproven quiescence | Withdraw eligibility, fence routes, retain unsafe-incarnation restriction at guest or other surviving recovery authority. No new authority merely because the Endpoint/Registry died. |
| Verified replacement (default after uncertainty) | For owned: positively reclaim original containment under exclusive custody, launch and verify different incarnation/peer. For attached: external operator provides a verified new incarnation; no implicit kill. |
| Qualified same-incarnation recovery | New admission only if old authority fenced, no in-flight or hidden managed activity, relevant cleanup/publication obligations positively resolved, recovery authority current and profile allows this. If owned, retain valid original custody and verify peer relation. Unknown old invocation outcome is still unknown unless actual result evidence is available. |

The guest can conservatively mark an involuntary lease loss unsafe even if an Endpoint died before sending its quarantine notification. Only a positive clean handoff may clear ordinary session occupancy; failed cleanup cannot be erased by `cleanup_finished`. A crash after guest terminal send but before host observation is not an automatic clean handoff. Preserve safety facts at the boundary that survives the host restart, not by adding a second host scheduler or durable per-call ledger. A guest process restart is a new incarnation only if verified in the selected trust model. If an attached deployment cannot establish recovery/freshness, it stays unavailable; do not infer OS reclamation from network evidence.

Clean handoff is permitted in the initial serial managed profile only when its conditions are positively established. Stronger recovery after uncertain arbitrary Python effects may require workload-specific evidence or external reconciliation. It is a legitimate alternative, but a proof contract, not a boolean `reuse_anyway`. An operator acknowledgement of risk is not proof of safety. Managed serial activity evidence cannot certify hidden native threads or external effects. Where trusted workload declares relevant quiescence capabilities, qualify them explicitly. No universal rollback, resurrection of scopes, or exactly-once effects.

## 2. Publication, settlement and cleanup

### Separate facts

- Request identity correlates a logical operation; semantic attempt identity correlates the intended dispatch; selection observations distinguish rejected routing candidates under the same original budget. Trace/span is diagnostic. Duplicate request identity is not deduplication.
- `rejected` means positive proof of non-dispatch according to the operation contract. `completed` is a matching validated terminal physical result, including semantic failure. `unknown` means no such proof at the observer. Endpoint physical truth and caller observation can differ.
- Guest commits staged exports after whole-frame validation. The Endpoint owns local route publication and original caller association. A guest commit or `GenServer.reply` is not sufficient proof that a resource token reached the designated consumer boundary.
- Cleanup is orthogonal to physical completion and delivery. Logical revocation, confirmed resource cleanup, unresolved cleanup and verified destruction are distinct.

### Initial publication mechanism

Allocate stable operation identity before any dispatch, and allocate/propose scope/resource identity before dispatch where possible; for guest-generated handles correlate the export batch to the pre-existing operation and existing scope. Preserve identity through Pool, proxy, Endpoint, Session and Guest. The original owner and delivery path are different identities. Resource handoff must be correlated to both. Pending publication belongs to Endpoint alongside its existing scope/attempt state; Guest owns its own staged/committed objects. The Pool only owns the job and delivery forwarding, not a new object table.

Use a bounded resource-only handoff/abandonment mechanism. For example, the consumer-side API adapter can confirm receipt for the specific operation while the Endpoint monitors the delivery path, owner and finite publication deadline. Scope/handle usable publication is fenced to the same owner/session; a proxy's acknowledgement is not the original consumer's. It is acceptable to conservatively retire if an acknowledgement is lost. The precise local acknowledgement protocol can be selected during implementation; it must cover the direct and pooled paths and keep resource state within existing owners. An application discarding a successfully returned token is ordinary owner responsibility, not proof that the transport failed. No need to acknowledge every copied value, and no new process per scope. If the API can instead establish handoff deterministically using an already-known owner-correlated resource identity, it may use that narrower proof, but unresolved publication still uses the selected default.

On possible dispatch with abandoned/unresolved resource publication: stop further admission, revoke affected session routes, retire session and resolve cleanup using the same incarnation/custody policy. The default intentionally may disrupt unrelated scopes in that session; never disrupt unrelated workers without evidence. A proven rejected creation does not retire a healthy session. Physical completion, if known, is retained in settlement/diagnostics; caller may observe delivery unknown. A late result never authorizes replay or resurrects a revoked token. Pool queue deadline is authoritative before submission; after possible submission the Endpoint owns physical settlement within remaining budget. Outer timeout may abandon delivery but cannot fabricate non-dispatch or independent cancellation. Ownerless obligations remain known even when no token exists; bounded counts are not remote heap censuses.

### Future recoverable publication / durable acceptance

Preserve operation identity, original owner authorization, stable resource identity or export correlation, versioned outcomes, fencing and abandonment semantics. A future owner-correlated lookup/release can recover a resource without replaying its creation; a durable job system may record acceptance/result ownership and deduplicate only its explicitly designed operation class. It must add real durability, authorization, retention, crash ordering and reconciliation. Existing invocation meaning, generated wrappers and live resource authority do not have to change to introduce that distinct profile. No generic acceptance ledger or dummy recovery callback now. Scope migration remains unsupported.

### Cleanup policy and monotonic truth

| Fact | Rule |
|---|---|
| Pre-dispatch close rejected, healthy route | Preserve original live resource and owner; retry of a never-dispatched request is not replay of Python effects. |
| Managed finalizer started | Revoke use as appropriate; do not start it again automatically if outcome ambiguous. |
| Finalizer fails | Preserve historical failure and unresolved obligation, revoke affected token, quarantine if safety unresolved; do not retry in later lease/scope sweep by accident. |
| Explicitly retry-safe cleanup | Applicable operation-specific contract, bounded attempts/budget and no overlap; may retry when its contract covers the actual failure including ambiguity if applicable. Record each outcome. |
| Positively resolved later | Current obligation may transition to resolved; historical failure remains visible through bounded diagnostics/appropriate telemetry. Recovery readiness still requires fencing/quiescence and authorization. |
| Verified process/containment gone | Physical capacity reclaimed; does not establish arbitrary external effects or successful user finalizer. |

Do not keep a callable in a live cleanup list simply because it raised; preserve an unresolved diagnostic/tombstone as needed, not an automatic second invocation. Existing guest authority owns this rule, including batch release, cursor exhaustion, explicit close and lease cleanup. Retain primary semantic error and cleanup fact separately. If no reliable terminal frame can encode a post-dispatch error, classify unknown instead of rejected. This design does not need a new cleanup supervisor or per-handle host mirror.

## 3. Durable custody and upgrade

### Mandatory owned-peer binding

Custodian has the original durable intent and verified containment receipt. Readiness requires binding authentication positively related to that exact launch. Initial path: fresh launch-scoped credential/proof provisioned only to the controlled workload, authenticated channel demonstrating possession (including server identity, not merely bearer-token client auth), and checked relationship between the verified receipt and launch credential. A deployment trust model must cover the trusted launcher, secret provisioning/storage, endpoints and provider inspection. Credential reuse or an address/name match cannot establish this relation. Per-launch credentials alone are insufficient if any unrelated peer can possess them. Use transport/provider equivalent evidence when established. Do not place secrets in logs or record payloads; persist nonsecret identifiers/references needed for recovery. Verify before ready/warmup admission, and fence changed peer/launch. Attached mode has no owned containment guarantee.

### Durable record format and crash order

The format version is independent of product release. Use a bounded, validated versioned record with a recoverable header (format/schema, provider, store namespace, intent ID, resolved manager domain and containment identity, identity algorithm version, nonsecret proof reference) and workload-specific information necessary to reconcile. Exact encoding and field names are implementation decisions frozen with golden fixtures; never reconstruct an old unit name using current hashing defaults. Original identity is authoritative. Keep immutable launch intent separate from evolving reconciliation observations; use existing provider storage, not a new journal service.

1. Validate exclusive authority, input and capacity; allocate unique launch intent and original resolved identity.
2. Publish complete record atomically and durably before launching: same-filesystem staged write, flush as supported, atomic no-clobber publish, directory durability as appropriate for qualified filesystem. No launch if publication not established. A partial temp is not an active record; uncertain final publication must be reconciled safely, never assumed absent.
3. Launch/inspect original identity; lost launch reply or missing receipt requires reconcile, not new launch. Verify pending manager jobs and containment/absence under provider assumptions.
4. Withdraw admission before planned retirement; positive absence/no pending launch proof and current exclusive authority precede record retirement. Retire durably; crash during retirement may retain a safely re-verifiable record, never erase an unresolved obligation. Bound active inventory by actual retirement, not eviction. Preserve corrupt/unknown records and report actionable diagnostics.

### Compatibility and graceful operation

| Change | Expected behavior |
|---|---|
| New release, same supported record/wire/semantic contract | Read existing records and preserve original identities. No hard reset required merely due to release version. A qualified clean handoff or other safe operational strategy may retain a worker; an abrupt controller loss still follows recovery policy. |
| Known compatible schema extension | Read using explicitly compatible reader semantics; preserve data needed by existing custody. Writers use a declared supported format, not incidental app version. Test old-record recovery by newer host. |
| Explicitly pinned compatible combination | Host selects an actually supported tested contract combination; preserve old interpretation while deployment is upgraded. If not supported, refuse rather than advertise pinning. |
| Incompatible schema or identity change | Preserve unknown record, prevent unsafe launch/reclaim/overwrite, expose operator diagnostics. Future case-specific migration with exclusive authority, backup/atomicity, proof of identity continuity and rollback/recovery qualification; no generic migration engine now. |
| Mixed old/new controllers | Never grant concurrent custody because of release compatibility. Exclusive authority transfer and fencing must still be positively established. |

A normal rolling release should be able to drain and update one worker/cohort while other healthy workers serve. The owner topology supports this with explicit withdrawal/readiness and replacement. Do not equate compatibility of persistent records with full hot upgrade, transparent live handle migration or guaranteed no downtime. Preserve the route to those stronger features; qualify each supported deployment sequence. The broader design targets ordinary same-format upgrades and safe planned drain/replacement, plus clean retention when proof is available. These are separate qualification claims, not current generated Guest continuity guarantees. Record readers for genuinely incompatible future formats and migration code are written only when that format exists.

## 4. Contract evolution and wire compatibility

Publish a compatibility matrix based on actual contracts, not a single product version. The canonical proto, frame/tagged body, capabilities, semantic operation namespaces, generated ABI and custody record schema are distinct. Reuse existing identifiers when sufficient; add version discrimination only where incompatible interpretation otherwise cannot be detected. An authenticated handshake selects an explicitly supported tested combination and effective limits before readiness; reject incompatible/unknown peers. A compatible product update may use the same contract identity. Broader mixed-version modes need demonstrated positive/negative interoperability and deployment sequencing; no unconditional release-number pins and no permissive fallback decoder.

The canonical tagged body must define closed authority-bearing fields, duplicate/unknown field handling, reserved tags, extension negotiation, map key domain, raw byte slices, signed integers and bounded digits, nonfinite floats and signed zero, text/Unicode, nesting and size limits. Enforce matching limits before expensive conversion where practical; both sides consume one shared vector corpus. Versioned extensions may represent Python-specific semantics without making Core interpret Python. Compare canonical bytes when used as identity; otherwise compare semantics. Actual generated protobuf descriptors must correspond to the canonical schema used for guest assembly. Validate correlation including worker/incarnation/session/epoch as appropriate before accepting terminal authority. A malformed or miscorrelated terminal after possible dispatch is unknown. Control-plane renewal/cleanup must receive progress under qualified ingress; lease expiry alone does not prove cessation.

## 5. Python, generated bindings and environments

The goal is faithful FFI, not a lossy lowest-common-denominator bridge. Specify supported Python type and operation domains, preserve dict/kwargs order, exact integers within bounds, tuple/list and bytes/text distinctions, omission versus None, and explicitly document representation of aliases, cyclic graphs, identity and materialized snapshots. An unordered Elixir map convenience has no insertion-order history; provide explicit ordered inputs. Python dictionary key equality/hashing is Python semantic policy; never silently stringify keys or collapse distinct supported values. Unsupported cases fail with explicit semantic errors or scoped references under the chosen result policy; do not claim universal exact copied representation of arbitrary Python objects. Numerical tolerances apply only where an operation/domain justifies them, not to mask codec corruption.

Managed activities (including pull cursors) have explicit ownership, lifetime, cancellation/refusal and cleanup semantics. Synchronous initial profile refuses identifiable unsupported async activity including nested exports; arbitrary trusted Python/native work can escape managed observation, so global quiescence requires workload evidence. A managed cursor must not remain managed if passed to unrestricted mutation/advancement; use distinct raw trusted references or explicit irreversible relinquishment and invalidate managed routes/aliases as needed. No rollback of arbitrary Python effects. Broader async or parallel profiles need independently negotiated capacity and activity ownership, not just a thread count or awaitable flag.

Compiler plan/semantic ABI identity, immutable generated artifact/provenance, environment evidence and host deployment approval are separate. Canonical deterministic plan/digest, explicit namespace inventory and immutable verified output. Normal regeneration and compatible release changes should not gratuitously invalidate structurally compatible call sites. Integrity verification is not proof of origin; offline reproducibility, native ABI/export comparison and deployment approval are distinct checks. Env owns declared/pinned environment and resolution; actual imported package/module evidence and explicit host approval support portable bindings and qualified alternatives. Initial approval snapshot is scoped to generation/current fence and policy; refresh or withdraw admission as described in configuration. No duplicate Observer or hidden compile-time generation.

Scale qualification by differential comparisons to native Python, including generated and dynamic calls, native descriptors, error type/shape, iteration/cleanup, aliases, arrays/tensors and representative scientific, ML and general libraries. Use exact comparisons for discrete semantics; use documented library/dtype/device-specific tolerances for genuinely numerical comparisons. Unsupported library features remain explicit gaps, not ignored failures. No universal compatibility claims from a small fixture suite.

## 6. Initial contract profile and upgrade restrictions

The current serial profile uses PG2 guest framing and reviewed Python and Rust operation definitions. Python namespace `snakebridge.python/2` and descriptor ABI 2 identify Python semantics, not the Rust ABI. The future standalone attached gRPC client, excluded from active QC, uses protocol 1 and its own body contract. The independent guest artifact records schema and descriptor identities in addition to body/ABI. Linked has no persistent custody record. Independent uses the adapter's private original SubInd anchor/raw START/claim record and matching terminal confirmation. `snakepit.systemd.intent/1` and `etf-sha256/1` belong to the retained alternative Systemd design; unknown or unversioned records remain unresolved rather than being discarded. These are independently versioned mechanisms. The initial profile does not include dual-body decoding, ABI conversion, unknown-record migration or arbitrary same-incarnation recovery. An ordinary compatible release must preserve recorded identity and obligations; an incompatible release must not reclaim or adopt from an unsupported format without an explicit qualified migration. The independent identities are defined in [interfaces](interfaces.md#2-independent-contract-identities). Compatibility claims require [conformance qualification](qualification.md).

## Foundation compatibility

[D-17–D-26](20261219/foundations.md) separate semantic identity, public surface, build artifacts and approval. Old greenfield body/identity/schema formats are rejected, not silently translated. Resource domains do not permit migration; portable handles and native-local resources are distinct. Durable policy declares when approval is established and revalidated; the current private SQLite `jobs_v2` copied-value implementation explicitly defers principal-bound DurableIntent submission; the schema-5 design is a separate target. Never persist live exact-request grants. A semantic pair diff is not a complete public API or deployment compatibility proof.
