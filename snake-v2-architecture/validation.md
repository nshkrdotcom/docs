# Evidence, qualification and review

## Status

**The architectural source and contract fixtures are delivered; native qualification is incomplete.** This environment has Python but no `erl`, `elixir` or `mix`. Python `grpc`, `google.protobuf`, `grpc_tools`, protoc and protoc-gen-elixir are also unavailable. Native Mix attempts returned exit 127; the explicit toolchain checks return exit 2 with `status: blocked` and `qualification: not run`.

This is a material limitation relative to the requested compilation/Weld/consumer proof. Neither the ZIP filenames, authored protocol bindings, static review nor the passing Python tests establish that proof. There is no fabricated Weld tree, generated lockfile, package hash or downstream success record.

## Observed checks

| Command/check | Observed result | Interpretation |
|---|---|---|
| `snakebridge/scripts/check_python.sh` | Guest 13 pass; wire/lease 9 pass; observer 6 pass; live gRPC 2 skip; final exit 2 | 28 passing Python tests, with full qualification blocked. |
| `python3 snakepit/scripts/check_toolchain.py source` | Exit 2; Erlang/Elixir/Mix absent | No source compilation was possible. |
| Native `mix test` attempts | Exit 127 | No ExUnit result exists. |
| Python AST parse | 24 source/test/fixture scripts parsed | Python syntax evidence only. |
| `bash -n` | 11 shell scripts parsed | Shell syntax evidence only. |
| Dependency/module/source inspection | Core and Compiler dependency-free; Worker/Pool Core-only; Runtime Core-only in source mode; 12 Mix files including fixtures | Intended source separation is present; Mix's actual resolution remains unrun. |
| Independent architecture/code review | Concrete control-flow defects found and corrected; final changes re-read | Static review, with regressions authored but native tests unrun. |

The final Python output and toolchain report are retained under `evidence/`. Static inventory records source hashes and structural checks so this report is tied to the delivered files. It does not upgrade static checks into execution evidence.

## Executable acceptance surfaces

| Surface | Real path in the delivered code | Remaining proof |
|---|---|---|
| Pure contracts | Core types, tagged codec, request/outcome validation and Attempt reducer | Native compile/tests. |
| Independent endpoint | Worker Endpoint with Core Binding; deterministic failure/owner fixtures | Native compile/tests and real binding integration. |
| Pool alternative | Core Service replacement in integration; default Model/coordinator per-pool settings | Native public-caller execution. |
| Local Python | Generated wrapper → Bridge Runtime → local Executor → attached Endpoint → gRPC → separate guest process | Actual BEAM/gRPC run. |
| Owned local Python | Same caller path, Systemd provider and lifecycle pair | Actual supported host run and failure recovery. |
| Network Python | Same public binding; explicit remote TLS endpoint, external owner | Independently hosted TLS run. |
| Post-dispatch failure | Fixture proxy drops the connection only after the guest reports entry | Real unknown outcome and quarantine. |
| Stale reference | Replacement guest at same logical endpoint with a new incarnation | Real stale-handle refusal. |
| Offline bindings | Explicit observation data → pure plan/emission → immutable output → real BEAM/Docs fixture | Native compiler/export/Docs run. |
| Protocol agreement | Canonical Pit `.proto`; standard Elixir Protobuf DSL; Python descriptor/stubs; actual protoc comparison script | Compiler/service/wire equivalence. |
| Flat products | Real Weld schema 2, roots at each composition app, actual CLI wrappers | Probe-mode propagation, projection, verification and exact archives. |
| Ordinary consumer | Detached regular product sources and separate signed-Hex lane; both reuse public runtime acceptance | One contract copy, correct app/assets/dependencies and actual composed execution. |

The local attached fixture is a real separately managed process; it does not establish owned lifecycle authority. The Systemd fixture is a distinct opt-in host profile. Remote TLS is also separate. A test filter cannot accidentally select a destructive host profile through the generic gRPC tag; scripts use explicit file lists and distinct tags.

## Review corrections with architectural consequences

The review was conducted against the current correction documents and new source tree. It found and corrected these concrete mechanisms:

1. **Recovery inventory disappeared with the last desired worker.** Lifecycle stores now exist independently of the worker list. A retained empty store is still reconciled. Its declaration must remain until obligations are positively retired.
2. **Owned launch succeeded but endpoint startup discarded custody.** A live custodian remains when readiness fails; it requests reclamation while the endpoint child remains unavailable. Lost receipts inspect the original immutable intent. Custodian-establishment failure has a stricter host-start boundary than ordinary attached unavailability.
3. **Two workers could reclaim one another's launch intent.** Initial topology validation requires globally unique owned intent IDs before effects, including across stores.
4. **Graceful removal had no cleanup attempt.** Lifecycle traps exits and makes bounded best-effort reclamation; expiration retains durable obligation. Successful callback return or supervisor exit alone is not reclamation evidence.
5. **Inactive/empty Systemd state overlooked queued activation.** Positive no-job evidence is part of absence/reclamation and prelaunch checks. Missing or nonzero job evidence fails closed.
6. **A scope pinned to one busy worker blocked unrelated idle capacity.** Pool admission now considers an available eligible member even when another affinity entry is queued; the pure model has a regression.
7. **An original owner could die while a live forwarder waited forever.** Pool always settles the waiting `GenServer.call`: rejected before dispatch, unknown after dispatch. Owner identity and reply destination are not conflated.
8. **Replacement test imposed a timing-dependent unknown outcome.** It now permits proven pre-dispatch rejection, while the separate dispatch-barrier test still requires uncertainty.
9. **Observer docs disappeared through descriptor lookup.** Built-in callable documentation is acquired without evaluating arbitrary descriptors; a Python regression now passes.
10. **Private assets and status crossed unintended boundaries.** Consumer fixtures resolve installed module ownership; public custody status excludes raw provider/start exception terms. Unsupported nonlocal placement cannot be masked by a local startup error.

11. **Resource controls bypassed invocation settlement checks.** Bridge now uses one identity/capture/validation path for close and release, and validates scope-open replies and correlated errors. Endpoint/Pool/Executor report uncertain scope creation explicitly; an invocation Outcome cannot masquerade as a confirmed Scope.
12. **Selector authority was conflated with resource authority.** Direct worker scopes require matching authority/worker identity. Pool/custom selectors may route to another endpoint authority; Context defers that membership check to the selector, preserving the later distributed composition.

13. **Outcome metadata was not fully portable.** Core now validates optional worker metadata as exactly the bounded worker/incarnation identity, rejecting local process IDs and additional host state. Explicit struct and recursive value types make the portable data contract visible to native tooling.

These corrections are source-level evidence. The Python observer regression executed; the Elixir regressions require the unavailable native toolchain. They are not described as passing tests.

## Unimplemented capability versus unvalidated implementation

Network gRPC, owned lifecycle, native compiler emission, Weld manifests and consumer fixtures are **implemented in the skeleton but unvalidated in their real execution environments**. They must not be dismissed as future scope, but they also cannot be described as working deployments here.

Multi-BEAM routing, distributed fencing, durable jobs, callbacks, push streaming, same-incarnation recovery, zero-copy and alternative execution engines are **deliberately outside the initial capability profile**. The existing contracts identify their future integration point without providing a success stub or claiming those mechanisms exist.

This distinction is part of the architecture. The next reader can critique the actual decisions, inspect the intended guarantees in code, and see exactly which claims have executable evidence without rediscovering the design.
