# Code map and boundary justification

Paths below are relative to each product's `apps/<product>/` directory. Types and executable decisions in these files are normative; this map explains why each module exists. No extra process is implied by a struct, behaviour or namespace. All Elixir execution is unvalidated here.

## Snakepit

| Module | Source | Independent responsibility / status |
| --- | --- | --- |
| `Snakepit.Contract.Route` | `lib/snakepit/contract.ex` | Physical owner/incarnation identity; distinct from a local PID or logical slot name. |
| `Snakepit.Contract.Scope` | same | Caller-owned lifetime before/after worker binding. |
| `Snakepit.Contract.Handle` | same | Inert resource identity carrying exact route/scope/kind. |
| `Snakepit.Contract.Operation` | same | Guest-owned dialect/version/opcode payload, independent of runtime scheduling. |
| `Snakepit.Contract.Request` | same | One admitted submission's identity, budget and requirements. |
| `Snakepit.Contract.Ticket` | same | Local asynchronous owner wait/cancel identity; contains PID/alias and is explicitly nonportable. |
| `Snakepit.Contract.Error` | same | Fixed host categories and bounded diagnostic validation; no dynamic error atoms. |
| `Snakepit.Contract.Outcome` | same | Distinguishes known rejection/completion from possible execution. |
| `Snakepit.Contract.Limits` | same | One explicit set of finite local ceilings. |
| `Snakepit.Contract` | same | Contract version and shared bounded identity predicates. |
| `Snakepit.Contract.Credit` | `lib/snakepit/flow.ex` | Cumulative application acknowledgment and absolute windows. |
| `Snakepit.Contract.StreamEvent` | same | Ordered attempt-scoped data/terminal fact. |
| `Snakepit.Contract.Registration` | same | Revocable host callback capability bound to scope/route. |
| `Snakepit.Contract.Callback` | same | One causal callback invocation and remaining budget. |
| `Snakepit.StreamWindow` | same | Pure credit/sequence/terminal/resource-fence decisions; no stream process. |
| `Snakepit.Pool.Model` | `lib/snakepit/pool/model.ex` | Sole pure admission/binding/lease/retirement/close transition authority. |
| `Snakepit.Pool.Coordinator` | `lib/snakepit/pool/coordinator.ex` | Local process holding model and creator monitors; external effect execution closed. |
| `Snakepit.Value` | `lib/snakepit/value.ex` | Neutral semantic value grammar, bounded traversal/charge and handle discovery. |
| `Snakepit.Value.Wire` | `lib/snakepit/value/wire.ex` | One tagged wire projection, independent of language execution and socket code. |
| `Snakepit.Profiles.LocalOwned.LaunchIntent` | `lib/snakepit/profiles/local.ex` | Persist-before-launch identity/configuration obligation for the selected OS profile. |
| `Snakepit.Profiles.LocalOwned.LaunchReceipt` | same | Exact service incarnation/cgroup evidence; separate from intention or PID. |
| `Snakepit.Lifecycle` | same | Reserve/launch/reclaim semantics; a successful reclaim means absence, not signal delivery. |
| `Snakepit.Channel` | same | Connect/dispatch/close communication effects without dialect interpretation. |
| `Snakepit.Profiles.LocalOwned` | same | Selected systemd/cgroup provider; all effects explicitly unavailable. |
| `Snakepit.Profiles.GRPC` | same | Selected authenticated gRPC binding; all effects explicitly unavailable. |
| `Snakepit.Runtime.Worker` | same | Temporary physical-incarnation child contract; startup unavailable before guest allocation. |
| `Snakepit.Runtime` | `lib/snakepit/runtime.ex` | Host-owned instance composition and local resolver. |
| `Snakepit.Runtime.Pools` | same | Sibling pool recovery isolation; no scheduler decisions. |
| `Snakepit.Runtime.Unit` | same | Custodian-before-cohort dependency/restart relationship. |
| `Snakepit.Runtime.Cohort` | same | Coherent coordinator/task/worker recovery domain. |
| `Snakepit.Runtime.Custodian` | same | Sole future durable launch/debt process; current shell reserves nothing. |
| `Snakepit` | `lib/snakepit.ex` | Public local API, one deadline wait and conservative loss semantics. |

The Registry, DynamicSupervisor and Task.Supervisor are OTP primitives rather than custom replacements. The additional supervisor modules encode distinct failure relationships, not business layers. No worker-per-request, per-handle owner, session manager, cleanup registry, callback registry process or telemetry supervisor is included. The skeleton creates no production workers.

Python's `priv/python/snakepit_guest/__init__.py` owns the same neutral value types, validation and tagged representation for guests. `priv/contract/values-v1.json` is the shared valid/invalid corpus. `priv/proto/snakepit_v1.proto` declares the production envelope; no generated stubs pretend its transport exists. Test probes are outside `priv` and excluded from package files.

## SnakeBridge

| Module | Source | Independent responsibility / status |
| --- | --- | --- |
| `SnakeBridge.Context` | `lib/snakebridge.ex` | Explicit local controls and one shared deadline, separate from guest kwargs. |
| `SnakeBridge` | same | Stateless dynamic/generated invocation boundary over Pit. |
| `SnakeBridge.Python` | `lib/snakebridge/python.ex` | Python dialect lowering and argument shape; no ownership state. |
| `SnakeBridge.Compiler.IR` | `lib/snakebridge/compiler/ir.ex` | Common semantic type/effect/resource/async vocabulary and validation. |
| `SnakeBridge.Compiler.IR.Parameter` | same | Named value/default knowledge plus language-owned parameter details. |
| `SnakeBridge.Compiler.IR.Signature` | same | One signature alternative with independent provenance, parameters and result. |
| `SnakeBridge.Compiler.IR.Symbol` | same | Qualified semantic observation retaining alternatives and unknown facts. |
| `SnakeBridge.Compiler.Plan` | same | Single selected binding/export authority consumed by emission. |
| `SnakeBridge.Compiler.Frontend` | `lib/snakebridge/compiler/frontend.ex` | Explicit language interpretation/emission contract; no plugin registry. |
| `SnakeBridge.Compiler.Python` | `lib/snakebridge/compiler/python.ex` | Python descriptor/signature validation and one /3 emitter. |
| `SnakeBridge.Compiler` | `lib/snakebridge/compiler.ex` | Bounded indexing/selection/planning and frontend dispatch; publication unavailable. |
| `Mix.Tasks.Snakebridge.Check` | `lib/mix/tasks/snakebridge.check.ex` | Explicit trusted manifest check; no automatic custom compiler. |

`priv/snakebridge/python/snakebridge_guest/adapter.py` owns actual Python dispatch, bounded object/cursor state and transactional result conversion. `observe.py` supplies explicit bounded semantic observation helpers, with no autonomous discovery runner. There is no communication or launch code in the language package, and no copied common SDK.

The compiler remains in the shipped Bridge artifact because the initial consumer/dependency evidence does not justify another package. Its code has no runtime process or automatic effect. Moving it to another source project alone would not shrink the flat artifact installed by consumers.
