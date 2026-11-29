# Change log — post-remediation reconciliation

## This edition

This revises the supplied `snake-v2-architecture(4).zip` using the subsequent owner-adjudicated architecture (`snake-v2-architecture-revised (2).zip`), the original remediation work packages and the actual `snakepit-remediated.zip` / `snakebridge-remediated.zip` working trees. The original archive root `snake-v2-architecture/` is retained. No new policy adjudication, repository source changes or runtime qualification is claimed.

| Area | Changes |
|---|---|
| Governing architecture | Restored the owner-adjudicated decisions, requirements, standardized configuration and evolution contracts; retained D-01–D-15, original requirement IDs and C01–C12. |
| Diagrams | Retained seven source diagrams and added current implementation/proof notes; documented direct/pooled owner-bound publication and independent contract identities. |
| Concrete interfaces | New `current-interfaces.md`: body/ABI versions, publication, unsafe lease state, cleanup, HMAC launch proof, versioned custody, Env/Compiler and independent distribution. |
| Implementation status | New `implementation-status.md`: complete C01–C12 and R00–R16 source disposition, remaining skeleton work, qualification and deliberate deferrals. |
| Remediation plan | Integrated original R00–R16 work packages, acceptance matrix and traceability/exit rules; updated execution baseline and links. No acceptance IDs removed or marked passing. |
| Feature plan | Retained all E/W/N/P/G/O/F items and dependencies; made open source remediation and qualification explicit entry conditions. |
| Evidence | Current archive and file SHA-256 inventories, changed path lists, Git entry comparison and Python AST check. Old evidence preserved with explicit scope labels. |

## Retained owner adjudication (prior edition)

The previous governing edition incorporated owner rulings on the six audit issues plus standardized configuration. They remain authoritative:

- Replacement after unresolved execution uncertainty; positive recovery and clean handoff are permitted only with evidence.
- Retire affected session by default on unresolved publication; retain correlation for future granular/durable recovery, no initial ledger.
- No implicit arbitrary finalizer replay; bounded explicit retry-safe cleanup when supported, monotonic failure history.
- Mandatory owned-peer containment relation; atomic versioned custody and compatible-record identity preservation.
- Faithful supported Python semantics; explicit unsupported domains, large differential qualification.
- Centralized explicit owning-schema configuration; no hidden global settings or speculative policy switches.

No new Mix component, public product, scheduler, resource owner, configuration server or migration framework has been introduced by this document edition.

## Editorial / engineering judgments

The prior owner-adjudicated revision is treated as normative because the newly supplied bundle predates it. Source implementation is recorded as a realization, not an override. The full original remediation plan is embedded rather than requiring a second archive. Existing IDs, historical falsification criteria and earlier evidence remain useful. Exact initial implementation identifiers and source behaviors are documented, but no incomplete source mechanism is marked closed or supported merely because it exists. No new native qualification was attempted under the prior execution constraints.
