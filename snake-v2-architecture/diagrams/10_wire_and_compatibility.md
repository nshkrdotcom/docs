# 10 — Wire protocol and compatibility

[Architecture index](../README.md) · [Interface identities](../interfaces.md#2-independent-contract-identities) · [Configuration](../configuration.md)

## 1. Layered contract

```mermaid
flowchart TB
    Transport[TLS and bearer authentication] --> Proto[Protobuf Frame protocol 1]
    Proto --> Body[Bounded JSON snakepit.body/3]
    Body --> Fence[Worker / incarnation / session]
    Fence --> Req[Correlated neutral Request and Outcome]
    Req --> Val[Tagged Core values]
    Val --> Sem[Versioned operation namespace]
    Sem --> Py[Python ABI 2 or registered adapter]
```

The canonical schema belongs to `snakepit_grpc/priv/proto/snakepit_channel.proto`. Four unary RPCs share one envelope:

```proto
syntax = "proto3";
package snakepit.channel;
message Frame {
  uint32 protocol = 1;
  bytes body = 2;
}
service Endpoint {
  rpc Hello(Frame) returns (Frame);
  rpc Invoke(Frame) returns (Frame);
  rpc Close(Frame) returns (Frame);
  rpc Renew(Frame) returns (Frame);
}
```

The frame version is independent of body, capabilities, Python namespace and generated ABI. Full uncompressed frame size includes the five-byte gRPC prefix. Authenticate every RPC; only explicit local loopback development may use insecure transport. Peers reject unknown authority-bearing shapes, duplicate JSON fields, invalid UTF-8, oversized input and unsupported versions before execution. Neither executable pickle nor ETF is part of the runtime wire.

## 2. Session negotiation and request fencing

```mermaid
sequenceDiagram
    participant E as Endpoint
    participant S as gRPC Session
    participant G as Guest channel
    E->>S: Connect with explicit peer and limits
    S->>G: Authenticated Hello / claim
    G->>G: Validate profile and lease availability
    G-->>S: Worker, incarnation, session, limits, body and capabilities
    S->>S: Match expected peer, profile and owned proof if required
    S-->>E: Fenced binding identity
    E->>E: Evaluate readiness and requirements
    loop Lease lifetime
        S->>G: Renew current session
        G-->>S: Matching fence or rejection
    end
    E->>S: Invoke request with remaining duration
    S->>G: Fenced invocation
    G-->>S: Fenced terminal outcome
    S-->>E: Matching outcome or unknown evidence
```

Hello establishes `snakepit.body/3`, `snakepit.future/1`, exact worker and new session/incarnation identity, and agreed lease/frame limits. The initial profile requires exact agreement. The capability map declares exact operation namespaces, guarantees, extensions, trust profile, claims and bounds. Missing evidence cannot satisfy a required remote guarantee. Host-local requirements are selection/admission data, not credentials serialized into the request. Guest enforces namespace, scope and trust independently. Renewal and Close use the same current session fence; Close acknowledges closing, not successful cleanup.

## 3. Neutral envelopes and tagged values

The request body carries `request_id`, `attempt_id`, positive `budget_ms`, `operation` (`namespace`, `name`, nullable `ref`, tagged `payload`), `trace`, and optional `scope`. The transport adds the current session fence. The outcome carries `status`, request/attempt identity, trace, tagged `value`, `error` and worker identity. Error data has bounded `code`, `message` and tagged `details`. Status is `rejected`, `completed` or `unknown`; a completed error is not a rejected effect. Match all expected fences and correlation before using results. A malformed or mismatched terminal after possible dispatch is unknown.

| Tag | Payload and interpretation |
| --- | --- |
| `null` | No value field; semantic null |
| `boolean` | JSON boolean, distinct from integer |
| `integer` | Canonical signed decimal string, at most 4,096 bytes including sign; no leading zeros or negative zero |
| `float` | Finite floating point JSON number, preserve supported signed zero |
| `string` | Valid UTF-8 text |
| `bytes` | Canonical padded base64 representing opaque bytes |
| `list` | Ordered recursively tagged elements |
| `map` | Unique UTF-8 key/tagged-value pairs; canonical sorted keys for encoding; no Python insertion-order guarantee |
| `extension` | Explicit namespace and name plus recursively tagged value; interpreted by supporting semantic profile |
| `handle` | Closed scoped identity shape; authority checked before use |

Every user value is tagged; a user map containing `type` is still user data, not a control frame. Reject extra authority-bearing fields and duplicate keys. The default portable value bounds are depth 32, 10,000 items and 1,048,576 bytes; trace metadata uses depth 4, 64 items and 4,096 bytes. Structural JSON nesting is bounded before tree allocation. Check decimal and base64 sizes before conversion and validate decoded values again. Frame and value limits are independent. Shared cross-language fixtures specify exact accepted/rejected representations and preserve semantic equivalence; byte equality is required for explicitly canonical identity encodings.

Python dictionaries use the `python/dict` extension with ordered tagged key/value pairs, not neutral maps. Ordered keyword pairs preserve observable call order. Tuple, set, frozenset and nonfinite floats use explicit semantic extensions. Unsupported value domains fail or become authorized scoped references according to result policy. See [guest semantics](07_guest_semantics_and_trust.md).

## 4. Response validation and control progress

```mermaid
flowchart TD
    Work[Invocation may have effects] --> Stage[Guest prepares terminal and pending exports]
    Stage --> Size{Value and full frame valid?}
    Size -->|yes| Commit[Commit and send correlated terminal]
    Size -->|no| Abort[Discard pending exports and invalidate advanced cursor]
    Abort --> Error{Bounded completed error encodable?}
    Error -->|yes| Send[Send completed error]
    Error -->|no| Unknown[Unknown to caller; retire as required]
    Commit --> Match{Correlation and delivery valid?}
    Match -->|yes| Complete[Settle and publish resource if needed]
    Match -->|no| Unknown
```

Reserve sufficient control-plane progress for renewal and cleanup under bounded RPC ingress. Guest concurrency of RPC handlers is not physical semantic concurrency. A missed renewal or blocked cleanup cannot prove arbitrary execution has ceased. Reject unsafe peers and malformed messages with bounded trust-profile-specific diagnostics; credentials and arbitrary repr never enter default error text.

## 5. Compatibility matrix structure

Each supported combination declares exact envelope/body/capability/semantic identities, generated ABI, guest artifact and host release, interpreter/OTP constraints and known custody readers. Compatible product releases can share these identities. A matching protobuf descriptor alone cannot establish Python compatibility. Independently distributed guest assembly verifies actual canonical descriptor and RPC method mapping, not unrelated hashes. Admission requires supported negotiation before readiness; generation approval remains a separate host policy. Incompatible formats or profiles are rejected, not downgraded. The [qualification matrix](../qualification.md) exercises live compatible and incompatible combinations.

## Foundation refinement

Body 3 carries explicit operation ref and resource-domain fields on scopes and handles; real worker/incarnation/session transport fences are unchanged. See [foundations](../20261219/foundations.md).
