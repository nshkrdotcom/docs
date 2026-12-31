# First build · SnakeBridge Direct and Snakepit Direct

[Architecture](README.md) · [Runtime contract](20261219/direct.md) · [Acceptance](20261219/acceptance.md)

The smallest complete path runs real generated Rust and Python calls on local external guests. Use the same framed standard streams for both. A supported platform needs evidence from both languages on that platform. Qualify native Linux and Windows separately. Test alternative carriers only when claiming their capabilities.

## What has been exercised

The source guides and returned host records report generated calls on x86-64 WSL Linux and native Windows, including persistent clients, scoped buffers, contention, blocked output, controller loss and cleanup. Full with `pool: false` uses Direct; an explicit two-member Pool is also exercised. Local Independent and earlier bidirectional remote stdio histories are documented. The five detached local consumer modes passed on both hosts. Fresh final-pin authenticated qualification, broader library coverage, automatic provisioning and remote BEAM authority remain separate. Public package-registry publication is outside current development scope. See [current source baseline](current-state.md#qualified-development-evidence) for exact pins, scoped results and limits. See [qualification](qualification.md) for the recent local checks.

In the Bridge examples, `elixir run.exs local` selects the native Linux socket or Windows named-pipe relay. Plain `elixir run.exs` uses stdio.

## Choose custody

Start with [the Python and Rust examples](https://github.com/nshkrdotcom/snakebridge/tree/main/examples). Run `elixir examples/run.exs` from SnakeBridge on Linux or from a signed Windows development session. Each language renders one document, then three explicit clients render two documents each. The runner verifies 14 HTML results, 64 generated Python and Rust exports (`orjson`, `gzip`, `io.BytesIO`, `PIL.Image`, `httpx`; `serde_json`, `flate2`, `image`, `regex`), typed handle lifecycles, sentinel defaults, bounded compression, recursive codecs, and guest cleanup. The Rust Markdown entry remains an author-provided function.

| Development configuration | What owns the process | What survives controller loss |
|---|---|---|
| Linked on the original VM | One Sub session with one guardian Port, one native guardian and one guest per client | No recoverable session |
| Local Independent | `SubInd.Local.client()` (`apps/sub`) with `SubInd` (`core/sub_ind_core`) and the local `subd_ind` guardian | A private custody record and the original domain, subject to lease and retention |
| Remote Independent | `SubIndRemote.client/1` (`apps/sub`, `config :sub, native: false`) with `SubInd` (`core/sub_ind_core`) on the controller and an authenticated agent and guardian on the target | Recovery at the original host and namespace under a fresh attachment epoch |

Use `elixir examples/run.exs independent CONFIG` with the [deployment instructions](https://github.com/nshkrdotcom/snakebridge/tree/main/examples#independent-custody). Keep the execution authority on the controller. The agent runs only approved profiles and requires no BEAM on the execution host. Use the target's reviewed export digest and generated module together. Platform-specific binary hashes can differ while semantic identities stay the same.

Use uv for Python environments. The guardian launches the interpreter directly. On Windows pin the interpreter from the prepared environment and pass the child-only venv identity described in [the launch contract](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/direct.md). Include both in the approved agent profile. Verify direct OS parentage when measuring each guest.

The endpoint owns one serial lane in every configuration. A separate admission decision precedes dispatch. A terminal can carry a foreign error. Published references require live owner confirmation. After possible dispatch, loss without a terminal leaves the outcome unknown. Reclaim the original domain for cleanup only. Never replay START, renew an expired grant or restore an old reference.

## Run the Linux source consumer

Check out snakebridge, snakepit and sub as siblings. Follow the [toolchain and consumer guide](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/contract_development.md). From snakebridge run

```sh
scripts/prepare-linked.sh
scripts/check_python.sh
scripts/check_runtime.sh
cd integration/contracts
./run-prod.sh full.exs
./run-prod.sh measure.exs >_build/results.jsonl
```

The reviewed Python calls use math, zlib, builtins and a local fixture. The Rust executable links the numbers fixture and a hex facade. See [profiles and results](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/direct.md) for the supported types and scoped buffer limits. Each concurrent client has its own endpoint, Sub session, guardian and guest. The commands exercise linked stdio on Linux. Use the [native Windows instructions](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/contract_development.md#native-windows) for the equivalent run. Exercise each Independent route separately with the matching host profiles.

## Start with one client

```elixir
{:ok, profile} = SnakeBridge.Launch.profile("generated/releases", "python", PyExample.digest())
{:ok, client} = SnakeBridge.Direct.start_link(
  profile: profile, custody: %{provider: Snakepit.Sub.Binding})
try do
  :ok = SnakeBridge.Direct.await_ready(client, 10_000)
  {:ok, context} = SnakeBridge.Direct.context(client)
  {:ok, 3.0} = PyExample.sqrt(context, 9)
  receipt = PyExample.factorial_outcome(context, 5)
  {:ok, 120} = SnakeBridge.Result.project(receipt)
after
  {:ok, %{cleanup: {:confirmed, _}}} = SnakeBridge.Direct.stop(client)
end
```

Run from the prepared integration consumer with its generated modules and selected provider loaded. Reuse the ready context until shutdown. The convenience wrapper returns a projected value/error, while `_outcome` returns the correlated receipt; call one form per operation. A lost reply after possible dispatch leaves the outcome unknown. `SnakeBridge.start_link(pool: false, profile: profile, custody: ...)` delegates to the same path; automatic `pool: true` is refused.

## Build the generated client

The [example generator](https://github.com/nshkrdotcom/snakebridge/blob/main/examples/generate.exs) produces the Elixir wrappers, export tables and typed Rust entry point. The broader generation and deployment contract below also covers planned artifacts.

1. The observer records trusted source declarations and environment evidence. Separate source model, projection, semantic interface and release identities. The compiler consumes immutable input and emits deterministic values without probing a host.
2. Generate the Elixir API, operation references and typed schemas, semantic manifest, deployment intent, export table or typed Rust module, and vectors. The build process writes these outputs. Compiling a generated client never installs an interpreter, imports foreign code or builds a guest.
3. Approve a release by exact implementation, handler and ABI digests. Resolve the Python interpreter and environment or Rust executable before startup. Verify the selected artifact and target at `Launch.resolve/1` before acquisition. The linked Python guest checks selected module identity after import; this is not proof of harmless import or every transitive dependency. The host supplies credentials and placement independently of the generated client.
4. Bridge prepares a neutral launch description. Worker checks binding, ownership, limits and required capabilities before acquisition and again against actual evidence at handshake. Reject a remote Linked process, an invalid Independent record/route or automatic pool provisioning.
5. Generated wrappers submit a reference, fixed arguments and reviewed options via SnakeBridge.Runtime.call. The catalog validates the request, lowers it and validates the resulting operation. The linked guest uses only installed bindings. Use the outcome companion for the execution receipt.

## Language boundary

The guest protocol carries selected operations, typed values and explicit resource identities. Snakepit owns framing, correlation, session control and transport progress. Bridge owns language-specific observation, exports, conversions and invocation. A Python handler can load only approved modules and dispatch through its export table. A Rust guest links the selected crate through generated typed exports and checks ranges before effects. Arbitrary Rust memory layouts are outside this ABI.

External guests support strict copied values by default. Scoped objects require negotiated support. A future embedded Python engine requires explicit trust with a serial lane, its own failure model and no external process termination guarantee. It cannot run Rust. A host can also supply its own executor through the Runtime context without starting an external guest.

Interoperability requires an actual generated call for each language. Check scalars, a binary spanning multiple reads, a foreign exception, scoped creation and release, and a distinct export from a second library. The generated call shape stays the same across [execution profiles](20261219/direct.md).

The consumer needs `snakebridge` and the selected `snakepit_sub` or `snakepit_sub_ind` adapter. Add `apps/sub` (`:sub`): for local Independent, configure the namespace against its approved `subd_ind` helper under `:sub` (`priv/installed-subd_ind.json`); for a remote-only controller, set `config :sub, native: false` (or `SUB_NATIVE_MODE=none`) with SSL and an explicit `SubIndRemote.client/1` route, needing no local guardian or Rust. Build tools run explicitly outside application startup. For a borrowed executor select `snakebridge_runtime` and provide the trusted Core executor. See [package ownership](diagrams/02_source_graph.md).

## Broader language and release targets

Beyond the linked subset, each language must deliver the entire lifecycle from locked inputs through observation, review, generated client, guest dispatch, deployment, failure handling and upgrade review. Coverage is measured against the declared public surface. Every omitted candidate needs a reason. An explicitly requested unsupported export blocks emission.

| Boundary | Rust | Python |
|---|---|---|
| Reproducible inputs | Record Cargo package ID, lock, source, features, target and toolchain. Compile typed dispatch against the actual dependency. | Resolve an isolated interpreter, locked distributions and target-compatible wheels. Run approved observation on both operating systems without ambient imports. |
| Required calls | Extend scalar, owned bytes and list support to records, optional fields and richer typed errors. Include a reviewed concrete `hex` facade and a structured result. | Generate approved module functions with positional and keyword arguments, omission versus `None`, defaults, bytes, nested values and native exceptions. Include a real installed dependency beyond `math`. |
| Ownership | Copy bounded owned data. Use reviewed concrete facades for generics and borrowed APIs. Keep native buffers and addresses inside the guest. | For a negotiated resource profile exercise the explicit owner grant for create, use, bounded materialization, cursor close and scope release. Reject foreign or stale handles. Generated receiver methods remain gated on typed receiver authority. |
| Delivery | Stage the executable and manifest outside Cargo's target tree. Rebuild while an older instance is running. | Stage the guest, import roots and locked environment recipe. Recreate the environment in a clean location and verify the resolved interpreter. |

For this broader target, both generators must emit typespecs, signatures, examples, return and error semantics, provenance, coverage and permitted upstream documentation. Review the same plan used for emission. A prose change or sibling export preserves the existing operation/interface pair. A changed callable contract requires fresh review. A matching pair alone never approves a binary.

## When to call the build complete

- **Before dispatch** check the exact operation/interface pair, selected binding, current worker fence, trusted deployment evidence, host grant, limits and deadline. A peer's capabilities grant no rights.
- **After dispatch** distinguish a completed value or guest error, a known rejection before execution and an unknown outcome after possible effects. Preserve trace, request and attempt identities. A correlated completion with an invalid semantic result keeps its status, suppresses the value and quarantines the worker. Never replay an ambiguous call.
- **Across instances** block one guest and observe another progress. Revoke, crash and replace the first. Reject its late replies and old handles. Confirm actual cleanup after owner and VM death. Windows requires a Job descendant witness. The Linux stdio consumer requires process-group cleanup. Processes that leave the group are outside that proof. Reject stronger requirements without evidence.
- **For every matrix row on each OS** record the exact build, dependency locks, route, evidence and unresolved failures. Run the [P/B release gates](20261219/acceptance.md) and compare generated calls against independent expected results. No skipped combination counts.



Continue to [the full system](full-system.md) for pooling, additional languages, distributed execution and packaging.
