# Python interoperability and binding-generation implementation

**Post-remediation entry conditions.** Current Python ABI 2 preserves ordered dict/keyword pair data, rejects unsupported managed activity and blocks ordinary managed cursor bypass. Compiler/Build now record explicit Plan and manifest identities. Complete R06–R08, R12–R14 and R16 before expanding generated APIs or managed activity profiles. The feature backlog below is not evidence that those mechanisms are qualified. See [implementation status](../implementation-status.md) and the [remediation plan](../remediation-plan/README.md).

These are implementation-phase requirements; the repository guides govern the settled skeleton contracts. Confidence is confidence in including the capability, not a completion score.

## P01 — Native descriptors and a complete callable/attribute taxonomy

**Include | Confidence: 99% | Owner: Bridge observation, Compiler IR and Runtime**

Scientific and ML libraries rely heavily on native/C-extension descriptors. Observe native method descriptors, wrapper descriptors, classmethod descriptors, member/getset descriptors, callable objects, Python functions and properties. For example, `list.append` is an instance-method descriptor, `dict.fromkeys` a class method, and `int.real` a data descriptor. A bound receiver is not an arbitrary positional argument.

Preserve public lookup route, origin/alias, descriptor kind, access direction (read/write/call where evidenced), and bound versus unbound signature shape. Use safe descriptor classification and retain explicit unknowns for custom descriptors; do not execute arbitrary descriptors to infer metadata or strip `self`/`cls` by spelling. Use the existing `/3` and `/4` base ABI; dynamic receiver operations remain available. Constructor invocation continues to call the actual class rather than directly calling `__init__`. This is required feature coverage inside the established model, not a reason to add a descriptor subsystem or another Mix project.

Record binding and unknown signatures even when a native callable cannot be safely inspected. Do not evaluate arbitrary custom descriptors in observation.

## P02 — Awaitable and async convenience

**98% | Runtime/Guest**. The initial managed synchronous policy refuses identifiable unsupported activity (ordinary awaitables, async generators/iterators and futures, including nested results); never return one as an ordinary successful managed handle. Complete ownership-aware diagnostics for created versus external awaitables. An opt-in asyncio profile is conditional: explicit event loop/task ownership, budget, cancellation, task-group cleanup and cessation; it need not permit parallel endpoint admission. Raw awaitable handles and async iterators require explicit activity lifetime contracts; do not enable by default.

## P03 — Cursor convenience and failure handling

**98% | Runtime/Guest**. Retain terminal invalidation after post-advancement encoding/frame failure, distinguish exhaustion, iterator exception, invalidation and uncertain delivery, and preserve unresolved cleanup evidence. Build bounded batch pull and optional Enumerable/lexical iteration helpers that close on early halt/error, preserve caller ownership, propagate deadlines and report individual results. No replay of next or silent skip; no push-stream emulation by an unbounded queue.

## P04 — Practical copied-value coverage

**Include | Confidence: 97% | Owner: Bridge value extensions**

Support complex numbers, bytearray, dates/times and datetimes in addition to neutral copied values, tuples, sets, non-string-key dictionaries, bytes and nonfinite floats. Ordinary data should not unexpectedly require remote ownership because the value vocabulary is incomplete.

Use versioned Python extension kinds and explicit conversion rules, with precision, timezone/offset/fold and naive-versus-aware distinctions documented. Bytes remain distinct from text; mutable bytearray copies are not aliases. Nonfinite/complex components and non-string map keys retain their meanings within bounded representations. Assess Decimal and memoryview from workload requirements; unsupported types can remain scoped handles. Preserve the existing recursion, size, collision and unknown-extension guards. Do not introduce unsafe pickle, ETF on the runtime wire, peer-created atoms, guessed date strings, or a duplicate transport codec. Core needs only portable tagged extension support, not Python type semantics.

## P05 — Result-policy ergonomics and bounds

**94% | Runtime/Guest**. Context selects copy (mixed scoped references), strict copy or root reference; materialization is explicit and does not release. Add user-facing controls, optional tightened traversal/materialization limits (never exceed negotiated bounds), convenience policies for large values and documented bounded conversion errors. Preserve pure Python kwargs, transactional exports and fixed generated ABI. F05 covers separate bulk/zero-copy profiles.

## P06 — Lexical resource scopes and explicit owner patterns

**Include | Confidence: 96% | Owner: Bridge Runtime convenience layer over Executor**

Provide a lexical helper that opens a scope under the intended owner, supplies a scoped Context to the body and attempts bounded close on normal return or exception. Preserve both the original failure and any cleanup uncertainty. Owner monitoring remains an endpoint responsibility; lexical cleanup is not proof of remote finalization.

Also document the long-lived stateful pattern: an application GenServer owns a scope and accepts commands from callers, rather than passing its handle/context to arbitrary Tasks. A copied-value invocation needs no scope. A host Task can perform independent copied-value work or establish its own scope, not inherit another process's ownership. Shared or transferable scope authority is an optional future explicit capability, not possession of a descriptor. This restores a practical use case without adding a Bridge SessionManager or per-reference process.

## P07 — Python context-manager semantics

**Include | Confidence: 92% | Owner: Bridge Runtime and guest semantic resources**

Python context managers implement enter/exit behavior distinct from generic scope release. Files, locks, transactions, inference modes and temporary configuration may require deterministic exit behavior while other scoped values remain live.

Provide explicit enter/exit or a lexical context-manager API layered on scoped invocation. Specify whether the entered value differs from the manager, cleanup on normal return and host exception, how a Python exception is represented to `__exit__`, and how suppression is handled. A host Elixir exception is not automatically a Python exception type/traceback; define a conservative mapping or explicitly limit host-side helpers. Python context-manager suppression can change semantics, so never infer it from generic handle release. Where Python thread-local/task-local context matters, an enter/body/exit operation may need one guest execution context rather than arbitrary interleaved RPCs. Async context managers follow the separate async profile decision. Document uncertainty: a transport failure after enter may leave guest state changed; a lexical helper cannot guarantee remote exit after loss of authority. Prefer guest-side context execution for tightly coupled effects when necessary.

## P08 — Structured foreign exceptions and ergonomic result handling

**Include | Confidence: 96% | Owner: Bridge guest error evidence and Elixir presentation**

A completed Python exception is an ordinary settled foreign result, not evidence that no side effects occurred. Provide bounded qualified exception type/module, phase (import/lookup/argument binding/body/serialization/finalization where known), optional sanitized traceback/cause and trusted adapter metadata. Redact by default; arbitrary exception stringification can itself execute Python code.

Bridge may expose result/raise adapters that retain the original Outcome and trace/request/attempt identity. Domain applications can translate known dtype, shape or out-of-memory evidence into ergonomic errors; heuristic text-derived interpretations must remain explicitly best-effort, not Core error categories. A completed Python error can follow side effects. Unknown outcome remains distinguishable even in a raising API. No automatic retry on a Python exception. No second result schema for generated bindings.

## P09 — Explicit Python object protocol operations, not hidden RPCs

**Include | Confidence: 91% | Owner: Bridge Runtime**

Offer explicit bounded representation, length, item access, membership and iteration over remote Python objects through the normal Context and receiver path. Local Inspect and string interpolation of handles remain inert/redacted; implicit RPCs can execute Python, block or require ownership. Optional protocol adapters must be scoped and documented.

Also retain explicit mutation and attribute access as first-class dynamic operations, including Python item operations when needed. Avoid synthesizing property access through unrelated method signatures. A small set of semantic helpers is sufficient; dynamic dispatch is the fallback for arbitrary Python special methods. This restores useful ergonomics without reintroducing hidden I/O or a host-side object mirror.

## P10 — Application Python helper modules and packaged helper functions

**Include | Confidence: 95% | Owner: Bridge explicit build tooling and Runtime**

Application-owned Python helper modules are a practical way to package glue, composite operations and stable library adapters without building a whole guest SDK. They are distinct from a restricted guest named-operation service.

Specify application-owned helper modules as declared Python artifacts with version/content identity, import namespace, dependency/environment requirements and optional public-function selection. Package them with the guest environment for both local and remote deployment. Expose them through normal dynamic calls or generated bindings using the same runtime ABI, scope ownership, value extensions and outcomes; allow a named helper convenience only as an explicit projection of those operations. A constrained service profile may expose an approved helper without granting arbitrary reflection. Discovery is explicit and bounded; helper changes invalidate the relevant observation/generation inputs. Do not restore global helper registration, arbitrary host filesystem path injection into remote workers, or request-supplied Python source evaluation as a default. A reusable, reviewed helper package is enough for the intended capability; inline evaluation is a separate trust decision.

## G01 — Availability and optional-symbol workflows

**98% | Observer/Compiler**. Extend first-class observed/stub-only/missing/import/inspection failure facts into richer discovery and reports. Required missing symbols fail by default; explicitly optional symbols can be omitted; unverified stub-only binding requires opt-in. Diagnostic stubs are subsequent feature work only when export shape is explicitly known. Preserve evidence separately from shape and do not fabricate descriptor kind or claim runtime availability.

## G02 — Multi-source signature and type evidence

**Include | Confidence: 98% | Owner: snakebridge_observer acquisition; Compiler evidence model**

`inspect.signature` alone is insufficient for native extensions, wrappers, overloads and incomplete annotations. Multiple acquisition sources should retain distinct provenance rather than select an unjustifiably precise signature.

Provide explicit bounded acquisition providers. Separate call-shape evidence from annotation evidence and documentation provenance. Parse static annotations/stubs without evaluating arbitrary code; do not call `get_type_hints` or execute forward-reference expressions by default. Preserve all meaningful overload alternatives and contradictions; do not choose a longest overload or synthesize an impossible union signature. Match class/instance/static binding correctly before deciding receiver arity. Retain positional-only, positional-or-keyword, keyword-only, variadics, missing vs explicit `None` defaults and qualified type identities. Unknown signatures still permit faithful container-ABI access; strict quality thresholds and reports let a consumer demand more evidence. Optional stubgen is an explicitly invoked, separately bounded tool with provenance, not a normal compilation dependency. The pure compiler receives observations and remains independent of Python.

Preserve runtime, native text signatures, `.pyi` stubs and documentation evidence as alternatives with provenance, argument kinds, overloads and unknowns. Evidence that suggests a type is not necessarily evidence of call shape or availability.

## G03 — Practical public-surface selection and coverage reporting

**Include | Confidence: 97% | Owner: snakebridge_observer discovery; Compiler plan**

Manual symbol selection is useful but not a complete library wrapping workflow. Provide reviewable explicit public-surface discovery and selection with bounded coverage.

Provide explicit discover/plan commands that output a reviewable, pinned selection. Support module/stdlib declarations and distribution-name overrides, include/exclude patterns, bounded submodule depth, public exports (`__all__`/re-exports where available), committed docs manifests (e.g. Sphinx inventory-derived), and optional scanning of configured `.ex` and `.exs` paths. Source scanning is a suggestion mechanism, not an implicit build authority; aliases, dynamic calls and macros cannot always be inferred. Explicit selection and dynamic calls remain the escape hatch. Support per-library method enumeration policy, declared-only fallback or explicit refusal when inherited surface size exceeds a limit; report the truncation/fallback rather than silently dropping APIs. Bound module imports, class methods, file count and emitted size. A plan report includes selected/omitted counts, signature and documentation coverage, unresolved symbols and estimated output size. Observation is explicit, and generation consumes the approved selection without discovering more symbols.

Support declaration-based used/all/docs-like workflows via explicit selection inputs, reviewed manifests and reports, not hidden source scanning at ordinary compilation.

## G04 — Idiomatic generated bindings over a faithful base ABI

**Include | Confidence: 96% | Owner: pure binding Plan**

The container-based `/3` and `/4` calling ABI preserves legal Python positionals, kwargs, Context and receiver. Ordinary Elixir functions, constructors and optional arguments are convenience projections of that ABI.

Specify optional signature-shaped convenience clauses as projections of the same Plan. The plan alone determines names, arities, receiver placement, positional/keyword separation, omission and overload alternatives, path, exports and docs. A wrapper may only express what the available evidence supports. Omitted arguments remain omitted so Python applies its own defaults; no guessed values. Avoid ambiguities between trailing keyword lists, ordinary Python lists/maps and host execution controls; explicit Context and argument containers remain universally available. Constructors call the class; class/staticmethods and instance methods retain their binding kind. Resolve naming conflicts (including a Python method named `new`, Elixir reserved names, property/method conflicts, and submodule/path collisions) deterministically and visibly. A user can select a layout and namespace without changing call semantics. Avoid an independent arity generator or special runtime route for convenience functions. Make convenience signatures an optional feature of the compiler, not a second compiler or replacement ABI.

## G05 — Documentation, discovery metadata and honest Elixir typespecs

**Include | Confidence: 96% | Owner: pure Plan projections; explicit docs acquisition**

Generated bindings also need readable documentation, signature quality, discovery and ExDoc integration. Raw escaped documentation is a faithful base; richer conversion must remain bounded and evidence-driven.

Produce conservative `@spec` declarations and docs from the same binding Plan, with known parameter kinds, overloads, omission/default information, return/handle possibilities, availability and provenance. The base ABI's typespec should reflect its actual context/argument/outcome interface. Use precise convenience specs only when evidenced; unknown return values must remain unknown or appropriately broad. Present origin/re-export path, unknown signatures, optional dependencies and the dynamic escape hatch. Provide a static generated index or ordinary generated metadata functions for discovery; no mutable runtime Agent/registry. Preserve safe docstring literal escaping, RST/Markdown conversion, equations and source-link sanitization as bounded pure transformations or explicit acquisition steps. External documentation is evidence, not proof of runtime availability. Preserve large-library docs manifests separately from runtime package discovery.

## G06 — Generation tooling polish

**96% | Compiler/Observer**. The canonical non-circular plan/generation identity, manifest-last immutable outputs, explicit ABI, namespace checks and independent integrity/reproducibility operations are selected. Add usable namespace/host/other-generation inventories, generation diff and provenance reports, CLI options and optional externally supplied authenticity/signature checks. No mutable current pointer, auto-deletion or compile hook. Distinguish identity from content integrity and deployment approval.

## G07 — Observer workflow buildout

**Selected component boundary | Owner: Observer**. `SnakeBridge.Build` retains its public module name inside `snakebridge_observer`, which depends only on Env and Compiler. Add explicit acquisition, discover/plan, stubs/docs, reproducibility and generation commands; relocate ancillary tasks/tests with their owning component. Observer-only consumers must remain independent of Runtime/Pit. Build tools never import Python during ordinary compilation.

## G08 — ABI conformance evolution

**95% | Compiler/Runtime**. Keep versioned data descriptors (ABI 2), namespace and context/args/kwargs/receiver ABI, immutable generation ID and explicit rejection of unsupported versions. Extend shared conformance fixtures across dynamic and generated paths, value/activity profiles and version evolution. No separate ABI Mix project. ABI, protocol, observation schema and environment compatibility are independent.

## Remediation prerequisites

Complete C03, C06, C08, C11 and C12 before broad wrapper and library expansion. Preserve ordered values and kwargs, define copied versus reference semantics, explicitly refuse unsupported managed activities and prevent managed cursor bypass. Cleanup history is monotonic; explicitly retry-safe operations only. Establish native-Python differential fixtures and verify both generated and dynamic paths. Semantic plan, generation artifact, provenance and approval are distinct; Observer solely owns Build/tasks/assets.
