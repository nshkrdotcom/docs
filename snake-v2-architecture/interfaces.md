# Interfaces and contract identities

[Architecture](README.md) · [Architecture contracts](decisions.md) · [Qualification](qualification.md)

The interface reference names the boundaries, version identifiers, data and effect contracts for the initial profile. Repository-relative module locations identify ownership, not separate public distributions. The [lifetime contracts](evolution-contracts.md) govern uncertainty and recovery.

## 1. Source ownership and distribution

The system comprises ten component projects, two tooling roots and two Bridge integration fixtures. The single source owner of `SnakeBridge.Build`, the generation Mix task and `snakebridge_observe` is `tools/snakebridge_observer/`. Composition does not define an alternate entry path. Bridge composition can expose the owner module through product projection, but cannot replicate it. The runtime guest package belongs to `core/snakebridge_runtime/priv/python/snakebridge_guest`; channel and launch belong to `apps/snakebridge/priv/python/snakebridge_channel` and `apps/snakebridge/lib/snake_bridge/guest.ex`. The independent Python distribution assembles only the guest and channel, not Observer. Pit owns the canonical schema. `Core.Publication` is an effect-local Core contract.

| Repository / owner | Concrete anchor |
|---|---|
| Pit neutral | `core/snakepit_core/lib/snakepit/core/{request,publication,binding,value,scope,handle}.ex` |
| Pit admission and custody | `core/snakepit_worker/lib/snakepit/worker/{endpoint,lifecycle,systemd,owned}.ex` |
| Pit scheduling | `core/snakepit_pool/lib/snakepit/{pool.ex,pool/model.ex}` |
| Pit host | `core/snakepit/lib/snakepit/{runtime,executor}.ex` |
| Pit transport | `extensions/snakepit_grpc/lib/snakepit/grpc/{binding,codec,config,session}.ex` |
| Bridge semantic ABI | `core/snakebridge_runtime/lib/snake_bridge/{context,python,runtime}.ex` and guest Python package |
| Bridge generation | `core/snakebridge_compiler/lib/snake_bridge/compiler.ex`; `tools/snakebridge_observer/lib/snake_bridge/{build,observer}.ex` |
| Bridge environment | `tools/snakebridge_env/lib/snake_bridge/env.ex`; composition `guest.ex` |
| Bridge distribution | `python/assemble.py`, `python/pyproject.toml`, both product Weld wrappers |

Braced path notation is a list of filenames, not a literal repository path.

## 2. Independent contract identities

| Boundary | Contract identifier | Compatibility meaning |
|---|---|---|
| Protobuf envelope | `Frame.protocol = 1` | Four unary RPCs, same frame envelope; not body compatibility by itself. |
| Hello/body | `snakepit.body/2` | Exact body profile required in Hello by both sides; mismatched body rejected. |
| Python operations | `snakebridge.python/2` | Versioned advertised semantic namespace. |
| Generated descriptor | integer `abi: 2` | Runtime rejects other generated descriptor ABIs; emitted module reports ABI 2. |
| Runtime ABI label | `snakebridge.abi/2` | Compiler and independent guest metadata identity. |
| Compiler | `snakebridge.compiler/2` | Semantic compiler identity, independent of Hex release version. |
| Plan encoding | `snakebridge.plan.etf/1` | Deterministic ETF Plan bytes with explicit encoding label; not arbitrary unversioned term encoding. |
| Manifest | `snakebridge.generation/2` | Immutable generation manifest with plan/options/input/file hashes. |
| Systemd record | `snakepit.systemd.intent/1` | Exact known shape and bounded safe ETF decode. Unknown/unversioned record is not automatically adopted. |
| Systemd identity algorithm | `etf-sha256/1` | Original namespace/intent and resolved unit/cgroup identities recorded; compatibility beyond this algorithm unqualified. |

A product-version change does not automatically change any row. Conversely an incompatible semantic row cannot be hidden behind a compatible product version. The initial profile requires exact body and ABI matching; dual-reader compatibility is a separately qualified profile. Compatible custody readers are required to preserve original recorded identity even when ordinary release versions change. The [evolution rules](evolution-contracts.md) govern any future widening.

## 3. Execution, publication and session transitions

`Request.resource/4` centralizes resource-operation construction. The request includes `request_id`, `attempt_id`, operation, positive remaining `budget_ms`, trace, optional scope and requirements. Scope/handle routing identities are distinct from local owner PIDs, publication refs and deadlines. `Request.default_budget_ms/0` is 5,000 and `maximum_budget_ms/0` is 86,400,000. Bridge Context supplies its own explicit call budget. `Outcome.valid_for?` and transport/Endpoint checks correlate settlements; a request ID is not a deduplication token.

The effect-local `%Snakepit.Core.Publication{owner, result, confirm}` is not a portable value, durable record or semantic acknowledgment of all results. In `endpoint.ex`, `publish_result` creates a monitor and timer tied to original owner and request deadline. Direct callers receive/confirm locally; pooled calls forward the envelope and the original caller confirms it. `confirm_publication` checks token, caller PID, session and deadline. A late or failed confirmation, owner death or loss of the binding with pending publication triggers conservative quarantine. The closure catches Endpoint exit. The Pool continues to own jobs, task references, reservation and queue deadlines, not object state. A lost confirmation reply, proxy death or competing deadline must preserve the same publication invariants.

```mermaid
sequenceDiagram
    participant C as Original caller
    participant P as Pool (optional)
    participant E as Endpoint
    participant G as Guest
    C->>P: Original operation and budget
    P->>E: Forward owner, IDs, remaining budget
    E->>G: Fenced request
    G-->>E: Matching terminal result after export/frame validation
    E-->>P: Local Publication envelope if resource result
    P-->>C: Forward envelope, no confirmation by proxy
    C->>E: Confirm token as original owner
    alt Same owner, session, deadline
        E-->>C: Confirmation, resource usable at API boundary
    else Abandoned / lost / stale
        E->>E: Retire affected session; preserve settlement fact
        E-->>G: Abandon session / stop renewal
    end
```

The direct path omits Pool. Qualification covers failures at every transition. Scalar copied outcomes do not require a publication acknowledgment. Endpoint owns admission and physical settlement; the Guest owns objects. A Pool timeout cannot establish cessation or non-dispatch after possible submission. A new host authority epoch cannot repair an uncertain guest execution.

`Binding.abandon/1` is a binding-specific capability; the gRPC implementation abandons the Session without a clean Close. `Binding.connect_owned/2` is a provider-specific capability required for owned readiness. Session-bearing bindings must support fail-closed abandonment without claiming clean disconnect; a binding without that guarantee cannot serve the corresponding profile.

Guest `Lease` distinguishes live same-claim Hello, voluntary close, active/expired/unsafe close and failed cleanup. `_unsafe` persists beyond successful cleanup of a retired session; `open` refuses the incarnation. Clean voluntary close plus successful cleanup can clear a session without clearing any prior unsafe fact. An expired idle session is conservatively retired. `Close` acknowledges closing, not cleanup completion; actual new admission depends on retained guest state and the selected proof model. Transport reconnection or a new lease cannot prove the old uncertain attempt resolved. No asynchronous cancellation of arbitrary Python is inferred.

## 4. Owned lifecycle and persistent custody

`Lifecycle.launch_proof/1` exposes the fresh per-launch secret to the connecting owned Endpoint only while the claim is eligible; Lifecycle stores the receipt, validates the launch-verified identity when claiming, and clears its secret after claim. `Systemd` provides `LoadCredential=snakepit-launch-proof:<ephemeral path>` using a fresh private source under `/dev/shm`; the durable record contains the credential reference, not the secret. The Python channel reads the credential at launch, then returns HMAC-SHA256 of length-prefixed UTF-8 claim nonce, worker ID, incarnation ID and session ID. Pit gRPC Session verifies the proof before accepting Hello. This is additive to ordinary channel authentication, not an alternative to TLS/token policy. The HMAC establishes possession in the configured trust boundary; actual credential isolation and containment/reclamation are external facts requiring real manager tests.

The Systemd record includes format, algorithm, manager domain, store namespace, intent ID, unit, control group/root, launch-proof reference, user, command, working directory, environment file and stop/memory/task limits. `immutable_record` writes a private exclusive pending file, syncs it, publishes a non-overwriting hard link and removes the pending name. `persist_intent` then syncs the recovery directory before launch. A matching existing record can be reused; incompatible or malformed records fail closed. `decode_record` bounds size and rejects compressed ETF. `inventory` reconstructs a known-format plan from record fields and compares its record and name. Record readers preserve original resolved identities rather than recomputing them from current algorithms or defaults. Unsupported formats require explicit qualified migration. `retire_record` checks authority and positive absence before deletion and directory sync. Filesystem crash ordering, retention of unknown obligations and manager job/cgroup absence require real provider qualification.

## 5. Python semantic ABI 2 and supported values

Neutral map keys and metadata ordering do not define Python dict ordering. Python dict values are `Extension("python", "dict", [[key, value], ...])`, with encoded keys/values in original order. `SnakeBridge.Python.dict/1` constructs this representation. Keyword arguments use ordered pairs with string keys; duplicate keys are rejected. The map input convenience uses `Map.to_list` and therefore cannot recover insertion order that did not exist in the input. Use pairs for order-sensitive calls. Omission is absent input, not Python `None` or a reserved keyword. Control options belong to Context/descriptor, never to the keyword data.

The guest keeps distinction among None, bool, int, text, bytes, finite float, explicitly tagged nonfinite float, list, tuple, set, frozenset, ordered dict and scoped reference. Unsupported extensions, cyclic copies, value bounds and duplicate dictionary keys are rejected. `copy` may include scoped references for opaque leaves; `strict_copy` must not; `ref` requires a real scope. Managed cursor handles use `next` and `close_cursor`, not reflective ordinary receiver, nested argument or materialization routes. Advancing an iterator then failing to publish/encode invalidates the managed cursor. Awaitables, async iterables and futures (including nested exact builtin containers) are refused; user object internals or hidden native activity are not proof of managed quiescence. The explicit raw trusted-FFI policy and any future asynchronous profile require separate contracts; constrained named-service execution remains distinct.

Cleanup revokes handle usability before finalization, keeps failed obligations and sets monotonic `cleanup_failed`. Guest lease cleanup cannot reopen unsafe incarnation. Repeated close of an unresolved revoked object cannot replay its finalizer. Explicit retry-safe behavior is restricted to declared operations with bounded retry and positive resolution; it is not a generic retry switch. Physical destruction is not equivalent to successful Python finalization.

## 6. Generation, environments and release artifacts

`Compiler.plan/3` is pure. `plan_digest` hashes deterministic ETF of encoding, bindings and canonical options; `generation_id` derives from compiler ID, runtime ABI, plan encoding and plan digest before emission. Generated module metadata includes `__snakebridge_abi__/0`, `__snakebridge_generation__/0` and exports. `Build.generate/4` requires explicit namespace and reserved-module inventory; it reads bounded uncompressed safe ETF inputs, writes a new destination, writes manifest last by same-directory rename, and never rewrites a current pointer. `Build.verify/2` checks manifest shape, identity consistency and file set/hashes; pinned manifest hash and input context are distinct checks. `verify_reproducibility/4` reconstructs Plan, identity and output. A self-consistent unsigned manifest is not authenticated provenance; verify against trusted pinned data or reproducible input as appropriate. Canonical identity must cover every semantic input and declared provenance field.

`Env.existing/2` resolves only an explicit interpreter and records operator-attested evidence; `valid_resolution?/1` validates explicit Resolution shape without discovery. Import-affecting environment overrides are rejected; bundled launch uses isolated Python and checks package origins, installed launch uses `-I -m snakebridge_channel --installed`. `Guest.profile/1` accepts exactly one of interpreter or Resolution, validates distribution/security/bounds and builds command/args/env without launching. The actual interpreter, environment files, dependency set and import evidence still need verification at the appropriate deployment boundary. `Env.Compatibility.approve/4` is explicit host policy; Context's generation approval map is generation/fence scoped. `nil` means structural-only checking, not approval. Approval snapshots include policy identity; withdrawal and revocation follow the explicit admission and context refresh rules.

`python/assemble.py` requires explicit canonical Pit proto and local `protoc`, compares normalized descriptor to authored Python descriptor plus RPC service/method mapping, and records schema/descriptor/binding hashes along with protocol/body/ABI. It does not install prerequisites. The independent distribution excludes Observer. Qualification exercises descriptor generation, wheel/sdist build and isolated installation, and actual Weld projection.
