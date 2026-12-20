# Minimum release contract for direct execution

The [first Lite build](../initial-build.md) requires one local BEAM and independent Sub Direct workers on native x86-64 Linux and Windows. On **each OS**, qualify Rust socket, Rust framed stdio, Python gRPC and Python framed stdio. All eight combinations are required. Host-owned credentials and approved workloads are assumed. A stub, an unavailable prerequisite, a skipped case or an empty suite blocks the claim.

## How to apply the gates

Run the shared contract and generation checks for each relevant build. Collect separate live P1–P3 and B2–B5 evidence for each combination. Compare the same generated copied calls and failures across both routes for each language. Include mixed Rust and Python clients on the same BEAM. Use the [qualification catalogue](../qualification.md) for deeper profile checks.

- For socket and gRPC, reject the wrong peer or release before readiness. Prove ordinary payloads bypass the Sub console. On Python gRPC, exercise explicit dynamic scope ownership, materialization, pull cursors and cleanup.
- For stdio, split and combine frames, exceed the byte limit, fill stderr while stdout stalls, lose a retained segment and revoke during a blocked write. Require bounded cleanup and an unknown outcome after possible dispatch. Reject unsupported resource operations before effects.
- For each staged language package, include the [required language coverage](../initial-build.md#what-counts-as-complete-for-each-language) and an upstream change reviewed against the generated surface. Record each OS, target, release, transport and outcome separately.

Additional transports, pools, independent recovery, remote authorities and NIFs earn separate claims.

## Develop against the following observations

| Gate | Public experiment | Required evidence |
|---|---|---|
| P0 · operation | Inject an invoke-only executor in each composition. Call a generated function, check external isolation and deployment grant without worker fences, and attempt unsupported resource controls. | No worker or registry prerequisite. Reject missing capabilities, embedded isolation mismatches and ungranted contracts before dispatch. Preserve correlation and uncertainty. |
| B0 · review | Permute inventories, change only prose, rename a wrapper, add an unrelated sibling route, request an empty preferred list and include an unsupported signature. | Stable replay, unchanged per-operation `operation_id` and `interface_id` across prose edits, wrapper renames and sibling additions, drift rejection under a pin, explicit empty selection and complete full accounting. |
| P1 · values and causality | Generate bounded nested values and command histories across two direct clients. Include reserved map keys, explicit bytes, UTF-8, signed extremes and repeated payloads. | Exact values and trace, request and attempt IDs on every reply. The external per-worker history equals admitted effects. |
| P2 · contention | Park A after admission. Race more callers on A and run B before releasing A. Repeat with different owners and a replacement with the same logical name. | A has one active call and bounded rejection. B progresses. No stale client can dispatch to a replacement. |
| P3 · certainty | Reject invalid, oversized, unavailable and fenced calls. Then inject semantic failure, deadline, caller loss, corrupt settlement and loss after the effect marker. | No effect before dispatch, one visible effect after. A known guest error is completed. Ambiguity is unknown, never automatically replayed. Late results cannot settle another request. |
| B1 · consumer | Generate preferred and full clients from the same approved inventories into fresh directories. Compile emitted clients and read their BEAM docs. Build the Rust dispatch against a real dependency. | Public names, arity, docs, output and omissions match the declared surface. Reordered input is stable. Ambiguity fails before publishing. |
| B2 · languages | Use generated functions on concurrent Python and Rust instances. Include omitted defaults, explicit None, bytes, integer limits, Unicode and invalid argument types. | Language-native results, distinct identities, correlated errors, no cross-talk. Assert an independent expected value, never just round-trip a codec against itself. |
| B3 · authority | Wrong credential or release, stale handle, wrong owner, close then reuse, same name after replacement. | Rejection without user work. Credentials and payloads absent from ordinary diagnostics. |
| B4 · physical failure | Kill the guest after it records an effect, kill the BEAM owner, stop normally and observe the surviving sibling. | Exactly one marker, unknown after lost reply, sibling works, original process actually gone within the cleanup bound. Require a Job descendant check on Windows. Linux Direct claims only root cleanup. |
| B5 · distribution | Run the same consumer through staged release assets in a clean directory with no checkout on its import path. | No undeclared host paths or interpreter state. Published docs contain both languages. Before distribution add the full artifact and signing gates. |

## Minimum method

Use the externally visible operation history as the model. A public Binding fixture is a controllable foreign peer. It records effects independently and supplies barriers. Never assert a private function, queue layout, reducer step, supervisor shape or log string. Use async ExUnit cases with per-case resources. Give barriers and cleanup finite outer watchdogs. The only timing assertion concerns a documented deadline. No sleeps to create ordering. Gate real OS claims separately with native process identity retained before the fault. Never infer death from a socket close or recycled PID.

Use deterministic examples for every failure boundary plus at least 100 generated bounded histories per run. Record seed, minimized history, toolchain and lock identities, platform, route and failed correlation IDs. Replay the seed and keep the smallest failing history as a permanent example. Controlled fault injection is mandatory. Random process killing, cluster simulation, soak tests and throughput budgets are deferred until the corresponding execution profile exists. A CI retry must retain the first failure.

Write a failing consumer scenario first, implement the least public behavior to satisfy it, then generalize the invariant. Reuse the same scenarios when a new binding is enabled. Keep public consumer tests separate from exploratory implementation tests. The source suites are executable specifications in progress. Release evidence remains empty until they run. A red live gate is intentional while bootstrap is deferred.

## Dependency decisions

- [ExUnit](https://hexdocs.pm/ex_unit/ExUnit.Case.html) owns concurrency and resource cleanup. [StreamData 1.4.0](https://hex.pm/packages/stream_data/1.4.0) adds [generation and shrinking](https://hexdocs.pm/stream_data/ExUnitProperties.html) with zero transitive package dependencies. Confine it to the Pit test consumer. No mocking framework, global patches or chaos daemon.
- Python uses [unittest](https://docs.python.org/3/library/unittest.html) and standard subprocess primitives. Only the real channel needs [grpcio](https://pypi.org/project/grpcio/1.85.4/) and [protobuf](https://pypi.org/project/protobuf/7.36.2/). Resolve matching wheels and transitive dependencies for each target. A pure Python harness does not make grpcio pure Python.
- Rust uses the [built-in parallel runner](https://doc.rust-lang.org/book/ch11-02-running-tests.html). The SDK needs no test crates. syn and serde_json belong to the observer. No second property engine. Elixir drives cross-language schedules.
- Onboarding uses [checked Mix locks](https://hexdocs.pm/mix/Mix.Tasks.Deps.Get.html), [isolated venv interpreters](https://docs.python.org/3/library/venv.html), [hash-locked packaging](https://pip.pypa.io/en/stable/topics/repeatable-installs/) and [Cargo metadata](https://doc.rust-lang.org/cargo/commands/cargo-metadata.html). A dependency check never substitutes for a run.

## Runbook and evidence

| Where | Entry | Coverage |
|---|---|---|
| [Pit consumer](https://github.com/nshkrdotcom/snakepit/tree/rfc/002-v2-architecture/integration/contracts) | [Pit onboarding](https://github.com/nshkrdotcom/snakepit/blob/rfc/002-v2-architecture/guides/contract_development.md), then mix test in integration/contracts | P0–P3 |
| [Bridge consumer](https://github.com/nshkrdotcom/snakebridge/tree/rfc/002-v2-architecture/integration/contracts) | [Bridge onboarding](https://github.com/nshkrdotcom/snakebridge/blob/rfc/002-v2-architecture/guides/contract_development.md), Python guest consumer and mix test with full generation | B0–B4, including managed routes and actual guest dispatch |
| Bridge external witnesses | fixtures/lifetime.py, then fixtures/staged.exs in an isolated installed consumer | B4 physical exit and B5 package execution |

These are target gates. The source suites still need managed-route and platform coverage. Attached gRPC alone cannot establish managed startup.

Doctor tools mode checks the base installation. Ready mode also requires resolved source dependencies. Bridge live mode additionally checks the generated files and staged executable. None is a qualification result. The first dependency resolution, OS runs and detached distribution remain open. Preserve a blocked result until each missing prerequisite or feature is supplied. Never count a filtered offline pass as the entire gate.

## Expansion beyond the first release

The [ecosystem vision](../vision.md) and [X qualification gates](../qualification.md#x--ecosystem-scale-and-integration-economics) define later breadth and marginal integration-cost evidence. Keep the minimum P/B release contract above intact. Use later cohorts to discover repeatable type mappings, domain facade patterns and reusable execution improvements; do not count emitted but uncompiled or unqualified bindings as ecosystem support. The separate mixed Lite/Full packaging gate remains mandatory before distribution under the [release boundary](lite.md).

The [foundation scenarios](../qualification.md#foundation-architecture-conformance-not-run) refine the existing minimum claims. No new language, bulk-data, NIF, streaming or durable profile is required merely to satisfy an architecture sketch. No qualification has been run.
