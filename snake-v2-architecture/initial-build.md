# First build · SnakeBridge Lite and Snakepit Lite

**[D-43–49 · Foundation freeze](foundation-freeze.md)** · Keep the eight deployment combinations. Add one focused concurrent session proof, one reviewed schema example per language and the mixed consumer gate. The serial fixtures alone cannot qualify the concurrent profile.


**[D-40–42 · Execution authority, late lowering and principals](execution-authority.md)** · [D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)

[Architecture home](README.md) · [Full system](full-system.md) · [Release evidence](20261219/acceptance.md)

**Build one complete local integration path for Rust and Python on native Linux and Windows.** A developer declares libraries, reviews a generated API and gets documented Elixir functions. An application chooses how many guests to start, passes a context to each call and can stop one guest without disturbing the others.

**Status** · This is the implementation target for RFC 002. Both repositories contain skeletons. All eight combinations below still need live evidence. The first successful call is an intermediate milestone.

**Develop against the [contract suite by implementation stage](20261219/acceptance.md#which-test-guides-the-next-implementation).** Start with neutral properties and generation. Use the same public scenarios on real guests as each route comes online. A missing prerequisite keeps its release gate open.

The [execution and compiler decisions](boundaries.md) and [native Rust design](native-rust.md) govern the skeletons below. Optional native profiles remain outside this matrix.

## What makes this path simple?

One BEAM owns the work. The host supplies a supervisor and chooses each instance explicitly. Each managed client pins one endpoint for its lifetime. One worker executes one call at a time. Start another client for independent progress. There is no registry lookup, pool checkout, durable queue, restart adoption or compiler on this call path.

```mermaid
flowchart LR
    H["Application supervisor"] --> A["Rust client A"]
    H --> B["Rust client B"]
    H --> C["Python client C"]
    A --> EA["Endpoint A"] -->|socket| RA["Rust guest A"]
    B --> EB["Endpoint B"] -->|stdio| RB["Rust guest B"]
    C --> EC["Endpoint C"] -->|gRPC| PC["Python guest C"]
    S["Sub Direct · one session per child"] -. custody .-> RA
    S -. custody .-> RB
    S -. custody .-> PC
```

Each client has its own credentials, admission policy context, budgets, session, pending call and stop handle. The application can run N Rust and M Python instances, including zero of either. A stopped or replaced client's context stays invalid. A caller that already has a suitable executor can borrow it through `bind` and skip worker creation. The managed path is the one this build must deliver.

## The required eight combinations

Each checkmark means **required**, with evidence collected for that exact combination. Use native x86-64 Linux and native x86-64 Windows. Use the MSVC target for Windows Rust builds. WSL supplies Linux evidence only.

| Guest and selected transport | Linux | Windows | What must work |
|---|:---:|:---:|---|
| Rust · `:socket` **default** | ✓ | ✓ | Authenticated loopback, bounded framed requests and typed guest dispatch |
| Python · `:grpc` **default** | ✓ | ✓ | Authenticated local channel, leased session, generated module calls and explicit scoped Python operations |
| Rust · `:stdio` | ✓ | ✓ | The same small copied Rust calls over a private framed pipe |
| Python · `:stdio` | ✓ | ✓ | The same small copied Python module calls over a private framed pipe |

**Why these three transports?** The two defaults keep ordinary request traffic off Sub's console path. Stdio gives both languages a socket-free option and a concrete check that changing transport preserves generated calls. Qualify the shared copied-value subset on both routes for each language. A Python operation requiring a live object scope must fail before dispatch on a copied-only route. Never fall back silently. Rust gRPC, Python socket, raw OTP Ports, CLI and NIFs are outside this matrix.

[Sub Direct](20261219/custody.md) owns launches in all eight combinations. Start the approved executable without a shell, establish the required containment and install bounded drains and a monitor before publishing a usable context. On startup failure revoke the session and confirm cleanup. For socket and gRPC, use launch-bound credentials and a direct BEAM-to-guest channel. For stdio, bind the handshake to the owned child and approved release. Reserve stdout for protocol bytes, bound frame size before allocation, handle partial reads and writes, acknowledge consumed output and drain stderr separately. Truncation or loss breaks the session. Keep revocation and teardown responsive with either pipe blocked. Large media stays native.

## What goes in the application

Choose the [Lite Mix roots](20261219/lite.md) at dependency resolution. Bring in Worker and the Sub extension for managed deployments. Include the socket binding for Rust, the gRPC extension and Python channel for Python gRPC, or the framed console adapter for stdio. The mixed reference application exercises all three. A Rust-only application must build without Python or gRPC. Keep observers and compilers in the build environment. Add a new library by changing the manifest and guest build, without writing another supervisor or transport.

## What the consumer does

1. Declare both libraries, pinned inputs, target, namespaces and preferred exports in one manifest. Review the planned API, exclusions and reasons.
2. Emit into a fresh directory using the reviewed ID. Run the same pair of commands with `--full` and a different output directory for complete inventory accounting. Full generation also works with Lite execution.
3. Build and stage the approved guests and generated Elixir package. Supply the host with the resulting deployment information and approved binding catalog. Development uses explicit options and project defaults without mandatory environment variables.

```sh
mix snakebridge.bind libraries.json --plan
mix snakebridge.bind libraries.json generated --expect-plan REVIEW_ID
```

Use the default `:contract_bound` profile. Both option lists include `catalog: catalog` for their installed release. Dedicated Sub Direct copied calls need no policy callback. Supply `admission_policy: policy` for shared, attached or scoped access. Build the catalog once with `SnakeBridge.Authority.catalog(pin, deployment_id, modules)`. Managed `python_opts` includes `export_table: absolute_path` for the matching release table. Keep raw Python experiments on a separately authorized `:trusted_dynamic` guest.

The intended application code below assumes an existing supervisor, host-approved options and generated namespaces. The application owns cleanup for each successful connection.

```elixir
{:ok, rust} = SnakeBridge.Lite.connect(supervisor, :rust, rust_opts)

try do
  {:ok, python} = SnakeBridge.Lite.connect(supervisor, :python, python_opts)

  try do
    {MyApp.Text.normalize(rust.context, "Example"),
     MyApp.Math.isqrt(python.context, [144], %{})}
  after
    SnakeBridge.Lite.stop(python)
  end
after
  SnakeBridge.Lite.stop(rust)
end
```

Select `transport: :stdio` in the corresponding deployment options with a compatible guest. The generated function, operation identity and user-visible result semantics stay the same. The host approves each deployment independently.

## Build both sides in this order

Follow the [Snakepit source](https://github.com/nshkrdotcom/snakepit/tree/rfc/002-v2-architecture) and [SnakeBridge source](https://github.com/nshkrdotcom/snakebridge/tree/rfc/002-v2-architecture). Paths below are relative to their respective repositories. Work on both operating systems from the first stage.

| Stage and exit condition | Snakepit owns | SnakeBridge owns |
|---|---|---|
| 1 · One reviewed Rust function and one Python module function reach an invoke-only executor | `core/snakepit_core` defines values, operation pairs, requirements, admission, trace and settlement. `core/snakepit_lite` binds a borrowed executor. | `tools/snakebridge_observer`, `tools/snakebridge_env` and `core/snakebridge_compiler` resolve, observe, plan and emit. `core/snakebridge_runtime` submits bounded semantic input. Installed definitions lower and assess both calls at the executor. |
| 2 · Both default routes execute real dependencies and stop cleanly | Complete `extensions/snakepit_sub` session ownership, monitor and cleanup. Connect `core/snakepit_worker` Instance, Direct and Endpoint to a new socket binding and `extensions/snakepit_grpc`. | Complete `apps/snakebridge_lite` managed bootstrap, the Rust host around `native/rust/crates/guest`, the Python guest under Runtime and `core/snakebridge_channel`. Verify the approved exports before readiness. |
| 3 · Both languages work over stdio without regenerated wrappers | Supply a reusable framed binding and a Sub console adapter. Share endpoint admission, limits and settlement with the defaults. | Add private pipe readers and writers to both guest hosts. Reuse their existing language dispatch and error mapping. |
| 4 · Each frontend delivers a useful documented library | Keep the execution contract neutral. Enforce scope ownership and bounded copied values. | Complete the language coverage below, stage reproducible guests and build local HexDocs-ready ExDoc for preferred and full outputs. |
| 5 · A clean consumer can reproduce all eight combinations | `integration/contracts` exercises concurrency, faults and custody through public interfaces. | `integration/contracts` exercises generation, real calls, documentation and release-only use with external process witnesses. |

The first gaps include built-in managed bootstrap, production socket and stdio adapters, Rust guest hosting, Windows live Python observation and automatic staging. Attached gRPC and recorded inventories are useful during development. Neither establishes the managed release claim.

## What counts as complete for each language?

Both deliver the entire lifecycle from locked inputs through observation, review, generated client, guest dispatch, deployment, failure handling and upgrade review. Coverage is measured against the declared public surface. Every omitted candidate needs a reason. An explicitly requested unsupported export blocks emission.

| Boundary | Rust | Python |
|---|---|---|
| Reproducible inputs | Record Cargo package ID, lock, source, features, target and toolchain. Compile typed dispatch against the actual dependency. | Resolve an isolated interpreter, locked distributions and target-compatible wheels. Run approved observation on both operating systems without ambient imports. |
| Required calls | Expand the current scalar subset to owned bytes, lists, records, optional fields and typed result errors. Include a reviewed concrete `hex` facade and a structured result. | Generate approved module functions with positional and keyword arguments, omission versus `None`, defaults, bytes, nested values and native exceptions. Include a real installed dependency beyond `math`. |
| Ownership | Copy bounded owned data. Use reviewed concrete facades for generics and borrowed APIs. Keep native buffers and addresses inside the guest. | On gRPC also exercise the explicit dynamic profile for create, use, bounded materialization, cursor close and scope release. Reject foreign or stale handles. Generated receiver methods remain gated on typed receiver authority. |
| Delivery | Stage the executable and manifest outside Cargo's target tree. Rebuild while an older instance is running. | Stage the guest, import roots and locked environment recipe. Recreate the environment in a clean location and verify the resolved interpreter. |

Both emit typespecs, signatures, examples, return and error semantics, provenance, coverage and permitted upstream documentation. Review the same plan used for emission. A prose change or sibling export preserves the existing operation/interface pair. A changed callable contract requires fresh review. A matching pair alone never approves a binary.

## When to call the build complete

- **Before dispatch** check the exact operation/interface pair, selected binding, current worker fence, trusted deployment evidence, host grant, limits and deadline. A peer's capabilities grant no rights.
- **After dispatch** distinguish a completed value or guest error, a known rejection before execution and an unknown outcome after possible effects. Preserve trace, request and attempt identities. A correlated completion with an invalid semantic result keeps its status, suppresses the value and quarantines the worker. Never replay an ambiguous call.
- **Across instances** block one guest and observe another progress. Revoke, crash and replace the first. Reject its late replies and old handles. Confirm actual cleanup after owner and VM death. Windows requires a Job descendant witness. Linux Direct guarantees root cleanup only. Reject stronger requirements without evidence.
- **For every matrix row on each OS** record the exact build, dependency locks, route, evidence and unresolved failures. Run the [P/B release gates](20261219/acceptance.md) and compare both transports against independent expected results. No skipped combination counts.

A useful first Windows consumer is Menu Nook calling a Glim foreground or authorized file-sampling operation. Collection policy stays in Menu Nook. Jarvis remains independent. A Windows-only operation cannot supply Linux evidence, so qualify the portable libraries separately.

Continue to [the full system](full-system.md) for pooling, independent recovery, additional languages, distributed execution and packaging.
