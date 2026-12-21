# 10 — Wire protocol and compatibility

[Architecture index](../README.md) · [Interface identities](../interfaces.md#2-independent-contract-identities) · [Configuration](../configuration.md)

## Frame layout

```text
u32be body_len | u32be meta_len | meta_len bytes of UTF-8 JSON | raw tail
```

The first length excludes its own four bytes. Require `2 <= meta_len <= body_len - 4`. The entire frame including both lengths is bounded by the smaller of 8 MiB and the negotiated cap. Metadata is bounded by the smaller of 1 MiB and that cap minus eight bytes. Check arithmetic before allocating. Parse partial reads incrementally. A gRPC Frame contains the same complete byte sequence with carrier overhead accounted separately. Disable automatic retry and compression on invocation.

A byte value such as `{"type":"bytes","value":{"offset":0,"length":3}}` selects the first three bytes of the tail. Traverse object keys in RFC 8785 order and arrays in order. Tagged string-map entries are already unique and sorted by UTF-8 bytes. Each offset equals the total length consumed so far. Empty slices share the current offset. Require exact consumption without overlap, gaps or surplus bytes. Pass actual binaries to handlers.

Reject duplicate keys, unknown fields, byte order marks, invalid Unicode, trailing non-whitespace, implicit defaults and noncanonical integers. Distinguish absent optional fields from required nulls. Limit lexical depth to 128 before parsing. Core values allow depth 32, 10,000 nodes, 1 MiB per scalar, 4,096 ASCII bytes per signed decimal integer including any minus sign, and finite doubles. Reject negative integer zero and unsigned values above 18446744073709551615. Trace and pool annotations are limited to depth 4, 64 nodes and 4 KiB. Check actual encoded bytes in addition to schema character counts.

## Identity and binding

Generate nonzero random 128-bit IDs in lowercase hexadecimal at effect boundaries and 64-bit nonzero spans. Propagate W3C trace context without requiring a telemetry exporter. Compare logical identifiers exactly. A digest identifies bytes. The authenticated peer and host policy establish the principal. Keep request, attempt, transport call, session, owner and domain identities distinct.

* PG2 uses `protocol=2`. Hello negotiates worker, release, deployment, guest incarnation, session, capabilities, frame limit and lifetime. Linked sessions have null TTL and no renewals. Lease sessions must retain independent control progress. Send selected operations only. Validate the complete session and authority binding and the exact attempt and trace on replies.
* PA1 uses `v=1`. Only the initial Hello request permits a null authority epoch. Its success binds the actual epoch in both envelope and body. All subsequent requests and successes match it. An unbound failure proves nothing about prior admission. A successful transport exchange can carry an unknown execution outcome.
* Negotiated leases range from 300 to 300,000 milliseconds. PG2 `renew` and PA1 `renew_owner` independently carry and echo a positive decimal `renewal_seq` starting at 1. Cache the latest receipt. Repeating that sequence cannot extend the lease. Reject stale, skipped, exhausted and expired renewals.
* For rejected and unknown calls, return a tagged null value, typed error, unchecked validity and evidence-based resource safety. A general guest error without correlated settlement cannot establish completion.

## Protocol definitions

Use JSON Schema Draft 2020-12. Resolve relative references locally. The schemas describe metadata. Real codecs also check byte limits and binding state.

- [Core values and invocations](../contracts/pit-core.schema.json)
- [PG2 guest exchange](../contracts/pit-guest.schema.json)
- [PA1 authority exchange](../contracts/pit-authority.schema.json)
- [Optional Jobs methods](../contracts/pit-jobs.schema.json)
- [Exact frame examples and malformed inputs](../contracts/frame-vectors.json)

The combined authority schema includes optional Jobs methods for validation. A Core-only runtime needs no Jobs service. A serial binding carries one outstanding invocation and allows bounded control progress. Concurrent lanes require explicit negotiation.

## 5. Compatibility matrix structure

Each supported combination declares exact envelope/body/capability/semantic identities, generated ABI, guest artifact and host release, interpreter/OTP constraints and known custody readers. Compatible product releases can share these identities. A matching protobuf descriptor alone cannot establish Python compatibility. Independently distributed guest assembly verifies actual canonical descriptor and RPC method mapping, not unrelated hashes. Admission requires supported negotiation before readiness; generation approval remains a separate host policy. Incompatible formats or profiles are rejected, not downgraded. The [qualification matrix](../qualification.md) exercises live compatible and incompatible combinations.

## Foundation refinement

Body 3 carries explicit operation ref and resource-domain fields on scopes and handles; real worker/incarnation/session transport fences are unchanged. See [foundations](../20261219/foundations.md).
