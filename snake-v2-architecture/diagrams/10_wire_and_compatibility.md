# 10 — Wire protocol and compatibility

[Architecture index](../README.md) · [Interface identities](../interfaces.md#2-independent-contract-identities) · [Current source](../current-state.md)

## Current source — serial guest PG2 frame

```text
u32be body_len | u32be meta_len | meta_len bytes of UTF-8 JSON | raw tail
```

```mermaid
flowchart LR
    A["4 bytes body length"] --> B["4 bytes metadata length"]
    B --> C["Strict JSON envelope and tagged values"]
    C --> D["Contiguous raw byte slices"]
```

`body_len` excludes its own four bytes and includes the metadata length word, JSON and raw tail. In the inspected serial codec `5 <= body_len <= 8,388,608` and `1 <= meta_len <= 7,340,032`, with metadata fitting in the body. The complete frame may be 8,388,612 bytes. Do not conflate that cap with the five-byte gRPC overhead. Incremental reads check the length before parsing and reject partial frames at EOF; an OTP packet-4 wrapper that already applied framing must not double-frame its own payload. The local IPC helper carries the complete PG2 frame, including the initial length word.

A linked invocation carries a reviewed reference and a lifted `Slots` payload (at most 64 strictly sorted, unique name/value pairs supporting bounded handles, extensions, `u64`, and exclusive handle consumes). The copied roots share 10,000 nodes, 1 MiB of content and depth 32. Closed wire types span `unit`, `boolean`, `i8..i64`, `u8..u64` (including `isize`/`usize` lowering), `f32`, `f64`, `string`, `bytes`, `json`, `dynamic` (bounded copyable values including nested `bytes`), `option`, `list`, `map`, `tuple`, `record`, `enum`, `flags`, `variant`, `handle`, and `json_document`. Recursive containers shift byte-tail offsets cleanly across nested lists, maps, options, and tuples. Ordinary maps cannot grant slot semantics. The result receives a fresh allowance. Escaped strings can consume more metadata bytes than their decoded length.

Frame validation accounts for the complete byte tail once. Each generated Rust argument reads only its checked range. An owned vector copies that range. A borrowed slice or UTF-8 view lasts through the call only. Empty ranges are valid, including at the end. Retained results still require complete coverage of the returned bytes.

A byte value such as `{"type":"bytes","value":{"offset":0,"length":3}}` selects the first three tail bytes. JSON object fields are visited in the codec's deterministic key order, arrays in order; every offset equals the bytes consumed so far. Empty slices share the cursor. No overlaps, gaps, or surplus bytes. Reject duplicate keys, unknown fields in closed shapes, invalid Unicode, malformed or noncanonical integers, out-of-range lengths, nonfinite floats and invalid identities. Neutral value constraints and actual frame byte/depth budgets are distinct; consult the codec and current schemas rather than extrapolating from a schema character count. Canonical semantic identities have their own encoding contract, not a claim of RFC 8785 canonical PG2 JSON.

```mermaid
sequenceDiagram
    participant E as BEAM Worker.Guest
    participant T as Selected carrier / custody
    participant G as Python or Rust guest
    E->>T: Bounded framed hello
    T->>G: Hello for approved release and deployment
    G-->>E: Worker / incarnation / session and capabilities
    E->>G: Exact session-fenced invoke
    G-->>E: Matching terminal response
    opt Independent lease profile
        E->>T: Renew native custody
        E->>G: Renew guest session
        G-->>E: Correlated renewal evidence
    end
    E->>G: Close when applicable
    E->>T: Stop and observe physical cleanup separately
```

`protocol=2` carries the serial PG2 exchange; Hello binds actual worker, deployment, release, incarnation, session, capabilities and lifetime. Linked uses null TTL and no renewals. Independent uses separate native and guest renewal; preserve the original deadline and sequence rules. Methods and exact shapes (including `cancel` and `settlement` schema entries) are defined by the checked-in codec and schema; schema presence is not evidence that every guest supports every method. Rejected and unknown outcomes carry bounded typed error evidence, not a speculative value. A general error without a correlated valid terminal cannot establish completion. Request, attempt, session, scope, owner, domain and trace identities have different meanings. Nonzero random 128-bit IDs and 64-bit spans are allocated at effect boundaries; trace is not authentication or deduplication.

## Future attached gRPC channel (standalone source extension)

The future `snakepit_grpc` extension is outside active Blitz QC and dependencies. Its standalone source owns `priv/proto/snakepit_channel.proto` and a client implementation for an independently supplied compatible server. Its attached unary `Hello`, `Invoke`, `Close`, `Renew` RPCs use protobuf `Frame { protocol, body }`, **protocol 1** JSON with `snakepit.body/3`; this is not the current serial PG2 raw-tail carrier. The attached codec uses tagged base64 bytes. Its 8 MiB bound includes protobuf message overhead and the five-byte gRPC prefix; host-wide receive configuration is explicit. TLS and token authentication are distinct from lifecycle authority. The repository also contains a separate session proto/contract seam. Current generated Python/Rust guests do not ship a gRPC server. A future unified PG2-over-gRPC carrier must be qualified separately; do not silently substitute it for the attached protocol. See Pit `guides/grpc_protocol.md` for the exact attached envelope and limits.

## Protocol definitions

JSON Schema Draft 2020-12. Current serial copies below match the inspected Snakepit repository byte-for-byte. Codec and binding state checks supplement schema validation.

- [Core values and invocations](../contracts/pit-core.schema.json) — current source.
- [PG2 serial guest exchange](../contracts/pit-guest.schema.json) — current source.
- [Exact serial frame vectors](../contracts/frame-vectors.json) — current source (92 vectors).
- [PA1 authority exchange](../contracts/pit-authority.schema.json) — retained design, not an implemented remote BEAM transport.
- [Jobs methods](../contracts/pit-jobs.schema.json) — retained schema-5 design, not the source SQLite schema.

[Contract inventory](../contracts/README.md) distinguishes current copies from the earlier design baseline. Proposed PA1 and Jobs schemas reference the preserved design Core schema to avoid silently changing their meaning when refreshing the live serial copies.

## Future authority and compatibility design

The retained target wire contract additionally specifies a whole-frame negotiated cap (including both lengths), minimum metadata length 2, RFC 8785 object-key traversal, unique tagged map entries in UTF-8 order, lexical JSON depth 128, Core value depth 32 and 10,000 nodes, 1 MiB scalar limit, signed decimal integer limit 4,096 ASCII bytes including sign, uint64 upper bound 18446744073709551615, finite doubles, no negative integer zero, and trace/pool annotations of depth 4, 64 nodes and 4 KiB. It rejects BOMs, trailing non-whitespace and implicit defaults, distinguishes absence from required nulls, propagates W3C trace context, and requires carrier overhead accounting with no automatic invoke retry or compression. The target rejected/unknown receipt has tagged null value, typed error, unchecked validity and evidence-based resource safety. These are retained design requirements, not an assertion that each is enforced identically by the current serial codec.


PA1 uses `v=1`. Only initial Hello permits a null authority epoch; success binds the actual epoch in envelope and body. Subsequent requests and successes match it. An unbound failure proves nothing about prior admission. A successful exchange can carry an unknown execution outcome. Design negotiated leases range from 300 to 300,000 ms; renewal uses positive decimal `renewal_seq` from 1, cached latest receipt and no extension on repetition; reject stale, skipped, exhausted and expired renewals. Keep PA1 owner-session and PG2 guest lifetimes independent. The combined authority schema includes optional Jobs methods; a Core-only runtime needs no Jobs service. Concurrent lanes, reverse initiation and streaming attachments require explicit negotiation and their own flow-control, cancellation, ownership and cessation evidence.

## 5. Compatibility matrix structure

Each supported combination declares exact envelope/body/capability/semantic identities, generated ABI, guest artifact and host release, interpreter/OTP constraints and known custody readers. Compatible product releases can share those identities. A matching protobuf descriptor alone cannot establish Python compatibility. Independent guest assembly verifies actual canonical descriptors and RPC mapping where protobuf is selected. Admission requires supported negotiation and explicit artifact/deployment approval. Reject incompatible combinations, do not downgrade. The [qualification matrix](../qualification.md) describes the required live compatible and incompatible cases; not all are exercised by the serial source path.

## Foundation refinement

Body 3 and semantic OperationRef/resource-domain fences are retained in the contracts. Worker/incarnation/session transport fences remain separate. See [foundations](../20261219/foundations.md) and [distributed execution](../future/05-distributed-execution.md).
