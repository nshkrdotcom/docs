# First build · SnakeBridge Direct and Snakepit Direct

[Architecture](README.md) · [Runtime contract](20261219/direct.md) · [Acceptance](20261219/acceptance.md)

The smallest complete path runs real generated Rust and Python calls on local external guests. Use the same framed standard streams for both. A supported platform needs evidence from both languages on that platform. Qualify native Linux and Windows separately. Test alternative carriers only when claiming their capabilities.

[Add a Python package or Rust crate](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/onboarding.md) walks through discovery, review, local preparation, repeat builds and the first call. Use the plan ID from the reviewed manifest. Changes to the observer, interpreter or dependency graph can require a new review.

## What has been exercised

The source guides and returned host records report generated linked calls on x86-64 WSL Linux and native Windows, including persistent clients, scoped buffers, contention, blocked output, controller loss and cleanup. Full with `pool: false` uses Direct; an explicit two-member Pool is also exercised. Local Independent and older remote forward-route/Windows-loopback histories are documented. The five detached local consumer modes passed on both hosts before the latest example revisions. Fresh final-pin authenticated qualification, the reverse route, broader library coverage, automatic provisioning and remote BEAM authority remain separate. Public package-registry publication is outside current development scope. See [current source baseline](current-state.md#qualified-development-evidence) for exact pins, scoped results and limits.

## Run the generated examples

From the SnakeBridge root in a sibling checkout of Bridge, Pit and Sub, run `elixir examples/run.exs` on WSL or `elixir.bat examples/run.exs` in the approved signed Windows development session. The [example guide](https://github.com/nshkrdotcom/snakebridge/tree/main/examples) covers toolchains and preparation. The runner generates clients, builds guests, seals the installation and checks cleanup. For one language and scenario, try `elixir examples/run.exs python media` or `elixir examples/run.exs rust basic`.

Each language runs a one-guest render, three concurrent clients rendering twice each, and a media case reusing one guest. The full run checks 14 HTML results plus byte conversions and failures. The example limits below are local to the selected operations. Core and PG2 retain their own budgets.

| Generated function | Python | Rust | Reviewed behavior |
| --- | --- | --- | --- |
| `render/2` | Python-Markdown | pulldown-cmark | UTF-8 text to HTML. Check each renderer’s trailing newline behavior. |
| JSON | orjson `loads/2`, `dumps/2,3` | serde_json `from_slice/2`, `from_str/2` | Python exchanges nested JSON values and bytes. Rust returns normalized text or typed data via from_slice_value and from_str_value. Serializers emit text or bytes. |
| Gzip | gzip `compress/2,3`, `decompress/2` | flate2 `gz_encoder_new/2`, `gz_decoder_new/2`, `multi_gz_decoder_new/2` | Check compressed output with zlib. Both languages drain readers with a 256 KiB output limit. |
| Deflate and zlib | — | flate2 `deflate_encoder_new/2`, `deflate_decoder_new/2`, `zlib_encoder_new/2`, `zlib_decoder_new/2` | The same reader conversion includes compatible constructors across `flate2::read`. |
| Image metadata | Pillow `dimensions/2` and mode helpers | image `image_reader_into_dimensions/2`, `guess_format/2` | Read dimensions of complete 24-bit uncompressed BMPs, describe RGBA channels or detect a signature. |
| Image pixels | Pillow | image | Both expose `inspect_image/2` and `crop_image/6`. Supply BMP24 or non-interlaced RGB/RGBA PNG8 with only IHDR, IDAT and IEND. Coordinates start at top left. Output is PNG. Each axis is at most 4096, each surface at most 4,194,304 pixels and each encoded buffer at most 1 MiB. |

Use the ready context for the selected release. The following calls reuse one Python guest.

```elixir
alias Snakepit.Core.Value.Bytes
{:ok, %Bytes{data: archive}} = PythonExamples.compress(ctx, %Bytes{data: <<0, 255>>})
<<0, 255>> = :zlib.gunzip(archive)
```

Use `RustExamples` with the Rust context. Both APIs expose matching `*_outcome` functions. A malformed document that reaches the parser can produce a completed foreign error. A rejected argument never reaches it. Neither case justifies automatic replay.

### Compile the client alone

After preparation, run these commands from Bridge’s `examples` directory.

```sh
MIX_ENV=client mix compile --warnings-as-errors
mix deps.tree --only client
```

On Windows set `$env:MIX_ENV = "client"` in a separate shell and run the two Mix commands. The only dependencies are Bridge Runtime and Pit Core. This checks the generated source independently of launch and observation. A host that starts a guest also selects Bridge and its chosen custody adapter.

## Choose custody

The example runner passes the selected configuration file to its child VM via `SNAKEBRIDGE_EXAMPLE_CUSTODY`. The host owns that file and the private namespace. Use the runner’s `independent CONFIG` or `both CONFIG` arguments. Mixed mode compares both renderers with Linked and local Independent in one VM.

| Development configuration | What owns the process | What survives controller loss |
|---|---|---|
| Linked on the original VM | One Sub session with one guardian Port, one native guardian and one guest per client | No recoverable session |
| Local Independent | SubInd and the original host's native guardian | A private custody record and the original domain, subject to lease and retention |
| Remote Independent | SubInd on the controller and an authenticated agent and guardian on the target | Recovery at the original host and namespace under a fresh attachment epoch |

Use `elixir examples/run.exs independent CONFIG` with the [deployment instructions](https://github.com/nshkrdotcom/snakebridge/tree/main/examples#independent-custody). Keep the execution authority on the controller. The agent runs only approved profiles and requires no BEAM on the execution host. Use the target's reviewed export digest and generated module together. Platform-specific binary hashes can differ while semantic identities stay the same.

Use uv for Python environments. The guardian launches the interpreter directly. On Windows pin the interpreter from the prepared environment and pass the child-only venv identity described in [the launch contract](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/direct.md). Include both in the approved agent profile. Verify direct OS parentage when measuring each guest.

The endpoint owns one serial lane in every configuration. A separate admission decision precedes dispatch. A terminal can carry a foreign error. Published references require live owner confirmation. After possible dispatch, loss without a terminal leaves the outcome unknown. Reclaim the original domain for cleanup only. Never replay START, renew an expired grant or restore an old reference.

## Run the Linux source consumer

Check out snakebridge, snakepit and the [pinned Sub revision](https://github.com/nshkrdotcom/snakepit#start-here) as siblings. Name the pinned checkout `sub_pinned`. Follow the [toolchain and consumer guide](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/contract_development.md). From snakebridge run

```sh
scripts/prepare-linked.sh
scripts/check_python.sh
scripts/check_runtime.sh
cd integration/contracts
./run-prod.sh live.exs
./run-prod.sh full.exs
./run-prod.sh measure.exs >_build/results.jsonl
```

The reviewed Python calls use math, zlib, builtins and a local fixture. The Rust executable links the numbers fixture and a hex facade. See [profiles and results](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/direct.md) for the supported unary types and scoped buffer limits. Each concurrent client has its own endpoint, Sub session, guardian and guest. The commands exercise linked stdio on Linux. Use the [native Windows instructions](https://github.com/nshkrdotcom/snakebridge/blob/main/guides/contract_development.md#native-windows) for the equivalent run. Exercise each Independent route separately with the matching host profiles.

## Start with one client

This snippet uses the separate `integration/contracts` fixture. Its generated `PyExample` and its release directory belong together. For the examples above, use `PythonExamples.digest()` with the examples release directory and its corresponding functions.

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
5. Linked wrappers use `SnakeBridge.Runtime.call` with named arguments and optional keyword domains. They submit a semantic reference and bounded input under the supplied Context. Context carries the trusted executor reference, target and semantic options such as budget, result policy, requirements, scope and trace. The selected authority resolves the definition and lowers the call. No path, network address or executable selector arrives in user arguments.

## Language boundary

The guest protocol carries selected operations, typed values and explicit resource identities. Snakepit owns framing, correlation, session control and transport progress. Bridge owns language-specific observation, exports, conversions and invocation. A Python handler can load only approved modules and dispatch through its export table. A Rust guest links the selected crate through generated typed exports and checks ranges before effects. Arbitrary Rust memory layouts are outside this ABI.

External guests support strict copied values by default. Scoped objects require negotiated support. A future embedded Python engine requires explicit trust with a serial lane, its own failure model and no external process termination guarantee. It cannot run Rust. A host can also supply its own executor through the Runtime context without starting an external guest.

Interoperability requires an actual generated call for each language. Check scalars, a binary spanning multiple reads, a foreign exception, scoped creation and release, and a distinct export from a second library. The generated call shape stays the same across [execution profiles](20261219/direct.md).

The consumer needs `snakebridge` and the selected `snakepit_sub` or `snakepit_sub_ind` adapter. Build tools run explicitly outside application startup. For a borrowed executor select `snakebridge_runtime` and provide the trusted Core executor. See [package ownership](diagrams/02_source_graph.md).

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
