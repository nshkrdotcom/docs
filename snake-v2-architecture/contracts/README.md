# Contract inventory

This directory separates the inspected serial protocol from the older complete design bundle.

| File | Status |
| --- | --- |
| `pit-core.schema.json` | Byte-identical current Snakepit source copy. |
| `pit-guest.schema.json` | Byte-identical current PG3 serial guest schema. |
| `frame-vectors.json` | Byte-identical current serial conformance corpus (64 vectors). |
| `pit-authority.schema.json` | Retained PA1 inter-authority design; not a source implementation. |
| `pit-jobs.schema.json` | Retained schema-5 durable job design; not the current `jobs_v2` SQLite store. |
| `design-baseline/` | Complete original five-file bundle, preserved byte-for-byte so historical schema references and vectors retain their original meaning. |

The root design authority/jobs schemas resolve Core references to `design-baseline/pit-core.schema.json`; this is an intentional reference-only adjustment, not a change to their design fields or a new wire version. Never validate current serial frames against the old corpus, or infer a running PA1/Jobs service from JSON Schema. Use the owning source codecs for contextual validation and current qualification. The attached gRPC protocol-1 JSON/protobuf definitions belong to the future standalone source extension, excluded from active QC. The current source copies are byte-identical to Snakepit `44b62e58442f6665330ded0e17f746c59cc0ff9b` (including lifted `Slots` with bounded handles, extensions, `u64`, and exclusive handle consumes).

[Current wire diagram](../diagrams/10_wire_and_compatibility.md) · [Current source baseline](../current-state.md)
