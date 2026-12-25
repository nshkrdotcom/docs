# System requirements

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-35 through D-39 · Settlement, bindings, composition, public API and admission](contract-ownership.md)**

D-identifiers refer to [architecture contracts](decisions.md); C-identifiers specify cross-cutting safety obligations. E/W/N/P/G/O/F identify future capability families. The system scope and structural/safety invariants define the initial design; the future capability requirements identify the extensions and their established owners.

## System scope

The [first Direct build](initial-build.md) defines the required delivery slice. This table also covers optional [Full system](full-system.md) profiles.

| Requirement | Architectural expression | Decision |
| --- | --- | --- |
| Operation execution | One required invoke/3 callback, portable target, requirements and correlated outcome | D-01 |
| Direct worker, several managed workers, optional named pool or custom selector | Portable Executor and Service; same generated/dynamic invocation contract | D-01, D-06 |
| Local Rust and Python guests, optional remote services | Authenticated socket, gRPC and private framed stdio by profile. Separate authority placement from guest location. | D-01, D-15 |
| Independently managed guest | Attached endpoint, exclusive guest lease, no inferred OS kill authority | D-07, D-09 |
| Verified owned worker | Sub Direct for the first build. Optional managed provider for recoverable custody. | D-09 |
| Independent source boundaries | Direct and Full roots with shared leaves. no leaf external deps in Core/Worker/Pool; pure Compiler | D-02 |
| Canonical public package ownership | Direct and Full coexist; one package per reusable application with a detached mixed consumer | D-02, D-04, D-16 |
| Host application owns OTP supervision | Explicit Runtime options, symbolic resolver reference, no autonomous Bridge tree | D-05 |
| Portable identity, trace and deadlines | Bounded types, duration budgets, fenced session and resource identity | D-01, D-07, D-15 |
| Centralized explicit configuration | Same owning-schema/default/validation/precedence convention per product; no redundant aliases or ambient product config | D-03 |
| Evidence of source, projected and consumer forms | Distinct native/source, real transport and actual projection/consumer checks | [Qualification](qualification.md) |

## Integration scale requirements

These structural requirements support the [ecosystem vision](vision.md); the breadth targets in that document are proposed expansion, not part of the minimum managed-worker release.

| ID | Requirement | Contract / owner |
| --- | --- | --- |
| X01 | Minimal copied-operation path | Invoke-only backend needs no synthetic worker, session, scope, registry, framing or unselected facilities; D-01, D-16 |
| X02 | Reusable integration pipeline | Bounded evidence, reviewed plan, paired emission, docs and coverage; distinct language semantics and per-operation identities; Bridge, D-13, D-16 |
| X03 | Compatible backend choice | Same semantic contract where demonstrable; independent deployment approval, isolation and lifecycle guarantees; Pit and host, D-01, D-06 |
| X04 | Composable distribution | One canonical owner per shared OTP app, module and private asset; detached mixed-root consumer; D-02, D-04 |
| X05 | Honest integration coverage and economics | Record exclusions and separate observed/emitted/compiled/qualified coverage, authored domain versus mechanical glue, and upgrade effort; D-16 |
| X06 | Native semantics and extension locality | Native differential oracles, explicit facades and profile-specific limits; no language-specific neutral Core changes simply to add a frontend; D-11, D-13, D-16 |

## Future capability requirements

| ID | Requirement | Contract / owner |
| --- | --- | --- |
| E01 | Shared Python environment contract | Env Spec/Evidence/Resolution, independent providers and explicit plans; D-03, D-10 |
| E02 | Usable local deployment | Explicit selected Sub Linked/Independent custody or external attachment; alternative verified providers such as Systemd separately qualified; no weaker owned fallback; D-09 |
| E03 | Setup/status/doctor | Env/host tools, explicit effects; capability contract |
| E04 | Independent guest deployment | Canonical Python source assembly, installed/bundled launch; D-04 |
| E05 | Observation/runtime compatibility | Host-approved deployment, current authority and exact request grant; D-10 |
| W01 | Eligibility-aware scheduling | Structural-only subscription cache, Endpoint final admission; D-06 |
| W02 | Session loss vs readiness | Fenced binding loss notification and independent settlement; D-07 |
| W03 | Workload requirements | Bounded neutral matching, profile/labels/facts, approved fences; D-06 |
| W04 | Workload readiness/warmup | Configured warmup in existing endpoint attempt machinery; D-07 |
| W05 | Drain/recycling/replacement/cohorts | Endpoint drain and cleanup route; explicit lifecycle policies; D-08, D-09 |
| W06 | Bounded ingress/isolation | Request/value/frame/queue budgets; bounded ingress policy within its owners; D-06 |
| W07 | Pool sharing policy | Disjoint default, explicit opt-in; D-06 |
| W08 | Safe failure policy/batch | Only proven non-dispatch unscoped reselection; bounded batch and backoff within Pool/composition; D-06 |
| N01 | Trust profiles/authorization | Trusted reflective vs constrained named service; D-11 |
| N02 | Negotiated capabilities | Versioned neutral schema, exact semantic namespace enforcement; D-07 |
| N03 | Guest adapter extension | One Guest authority, registered adapters; D-11 |
| P01 | Native descriptor/callable taxonomy | Observer/Compiler receiver binding evidence, existing ABI; D-13 |
| P02 | Awaitable semantics | Initial managed synchronous activity refusal, ownership-aware cleanup; D-12, C06 |
| P03 | Cursor terminal semantics | Invalidate after irreversible advancement/encoding failure; D-12 |
| P04 | Copied value coverage | Neutral tagged extensions; further Python values within Runtime/Guest; D-12 |
| P05 | Copy/ref/materialization policy | Context result control, separate literal kwargs; D-12 |
| P06 | Lexical resource scope ergonomics | Scoped ownership; lexical helpers; D-08, D-12 |
| P07 | Context managers | Explicit guest-side lifetime semantics within Runtime/Guest; capability contract |
| P08 | Structured foreign errors | Completed error/outcome contract; richer details within Guest/Runtime; D-12 |
| P09 | Object protocol operations | Explicit versioned operations; capability contract |
| P10 | Application Python helpers | Declared packages/registered operations, same invocation authority; D-10, D-11 |
| G01 | Availability and missing policy | Normalized failure facts, strict/optional omission/stub allowance; D-13 |
| G02 | Multi-source signature evidence | Provenance and alternatives retained; acquisition extensions in Observer; D-13 |
| G03 | Discovery/coverage | Explicit selection over recorded data; discovery and coverage |
| G04 | Idiomatic wrappers | Stable Python container calls by default, explicitly reviewed positional projections and positional Rust calls |
| G05 | Typespecs/docs/discovery metadata | Pure plan projections, no runtime registry |
| G06 | Generation identity/namespace | Compiler identity, canonical plan/options, immutable output and reserved names; D-13 |
| G07 | Independent observation/build tooling | Observer owns acquisition and Build; D-02 |
| G08 | Source and detached mixed Direct/Full consumers | One canonical owner per shared OTP app, module and asset. No checkout dependencies in the detached candidate |
| O01 | Derived telemetry/status | Synchronous injected sink, direct composition dependency; D-14 |
| O02 | Causal traces/deadline profiles | Portable trace/budget contract, workflow contexts; D-15 |
| O03 | Recovery inventory/store fencing | Exclusive lifetime authority, namespace, read-only inventory; D-09 |
| O04 | Script/isolated test topologies | Restart-stable symbolic Runtime.Ref; helpers within composition; D-05 |
| F01 | Push and bidirectional streams | Conditional; explicit flow control/lifetime required |
| F02 | Reverse callbacks | Conditional; authority, reentrancy and revocation required |
| F03 | Concurrent/free-threaded guests | Conditional; negotiated distinct execution profile |
| F04 | Embedded/alternative binding | Conditional; existing Binding seam, distinct containment |
| F05 | Bulk/zero-copy | Conditional data plane, no false sharing guarantee |
| F06 | Durable/distributed/resumable work | [Distributed execution](future/05-distributed-execution.md); separate authority and durable acceptance contract |

All configuration follows the centralized explicit convention in D-03 and D-04; standard tooling settings and explicit child-process workload inputs are distinct from product controls.

## Cross-cutting safety requirements

These obligations apply to every supporting profile; conditional expansions retain the same invariants.

| ID | Contract / acceptance boundary | Contract / related requirements |
| --- | --- | --- |
| C01 | Guest-side/recovery authority retains unsafe incarnation across host restart. Replacement default; clean handoff and qualified recovery possible only with positive proof. | D-05, D-07; W02, O03, F06 |
| C02 | Separate settlement/delivery; preallocated operation/resource correlation; unresolved publication retires session. Granular recovery is a conditional profile. | D-07, D-08; W08, P06, F06 |
| C03 | Revoke failed resource; preserve failure, no implicit arbitrary cleanup replay; bounded retry-safe recovery only with evidence. | D-07, D-12; P03, P07 |
| C04 | Authenticate executing peer as exact owned launch; no readiness if relation missing. | D-09; E02, O03 |
| C05 | Atomic versioned custody record, original identity, compatible updates, fail-closed unknown formats and positive retirement; case-specific migration later. | D-09, D-15; O03 |
| C06 | Ordered Python dict/kwargs, exact supported domains, explicit unsupported values/activities, managed/raw separation and scaled differential testing. | D-11, D-12; P01–P10 |
| C07 | Canonical configuration ownership and validation, explicit precedence/lifetime, per-instance isolation, safe diagnostics, no nonexistent policy switches. | D-03; E01, O04 |
| C08 | Versioned interoperable tagged-body, capability and semantic contracts; closed shapes, limits, negotiated matrix and actual BEAM↔Python fixtures. | D-01, D-04, D-06, D-07; N02, G08 |
| C09 | Operation-aware advisory routing, separate request/attempt/selection identities and proven non-dispatch, bounded ingress/control progress. | D-06, D-07, D-14; W01, W06, W08, O02 |
| C10 | Volatile operational action vs host desired policy; drain/exclusion/retirement cannot bypass resource/custody authority. | D-05, D-08, D-09; W05, O03 |
| C11 | Semantic identity/artifact/provenance/approval separation; manifest verification ≠ authenticity; actual import evidence; tested independent artifacts. | D-04, D-10, D-13; E04, E05, G06–G08 |
| C12 | One Observer implementation, one resource/admission owner, exclusive component ownership and trust-aware telemetry. | D-02, D-11, D-13, D-14; G07, O01 |

See [Configuration standard](configuration.md), [Lifetime and compatibility contracts](evolution-contracts.md), and [Qualification](qualification.md) for exact policy and acceptance boundaries.

## Structural invariants

The following properties apply in addition to the capability requirements. They are independent of process placement or implementation detail.

| Concern | Required invariant |
| --- | --- |
| Identity and late messages | Authority epoch, incarnation, session, request and attempt remain distinct; stale messages cannot restore authority. |
| Custody and reclamation | Retain original intent through failure. Reclaim exact verified containment only with exclusive authority; attachment grants no OS kill right. |
| Affinity and ownership | Endpoint owns local scope association; Guest owns Python objects; Pool derives affinity from the scope and never mirrors resources. |
| Admission and retry | Serial physical admission is explicit. Pool reservations are local accounting. Only positively rejected unscoped selection can be retried within the original deadline. |
| Dispatch and startup | Supervised bounded tasks and explicit start results; failed startup retains recovery obligation; lost launch receipt cannot authorize a second launch. |
| Security | Authenticated remote transport, closed versioned operation namespaces, bounded tagged values; no executable peer pickle/ETF or dynamic atom creation. |
| Timeout and cancellation | Unknown is not cessation. Pull cursor close/exhaustion has explicit lifetime. Arbitrary Python/native code is not assumed interruptible. |
| Restart boundaries | Registry loss restarts dependents; owned endpoint/custodian are coupled; unrelated pool restarts do not revoke healthy scopes. |
| Resource identity | Exact scope membership, no prefix deletion or live-handle eviction. Preflight nested handles before Python hashing, imports or effects. |
| Publication | Exports commit only after full-frame validation; caller publication requires owner-bound confirmation or conservative retirement. |
| Semantic evidence | Distinguish None, missing and unknown; preserve receiver binding and overloads; no guessed arity or arbitrary repr/default execution. |
| Generation | One Plan determines selection, names, paths, exports and ABI. Manifest committed last. No implicit generation or mutable active pointer. |
| Validation | Dynamic/generated calls share outcomes. Native consumers, actual Python channel and real provider evidence are distinct from pure model tests. |

See [future capabilities](future/README.md) for the functional extensions, [interfaces](interfaces.md) for contract identities and [qualification](qualification.md) for observable acceptance cases.

## Durable work in the Full jobs profile

[Decision status](local-jobs.md) distinguishes durable acceptance from execution and settlement.

An acknowledged job remains discoverable after a caller restart. Lost settlement after possible dispatch leaves the original attempt unknown. Never infer replay safety from a dead runner. See [Jobs](local-jobs.md).

## Foundational constraints (D-17–D-26)

FND-01 emit from one reviewed plan; FND-02 bind current grants to the actual operation and request; FND-03 fence resources by lifetime domain, not mandatory worker; FND-04 explicit language adapters; FND-05 separate semantic types and storage/transfer; FND-06 origin/item/projection and exact pair membership; FND-07 canonical independently composable generated packages; FND-08 preserve causal semantics across distinct lifecycles; FND-09 conjoin hard requirements and separate reservations; FND-10 versioned recipes and semantic upgrade review. See [foundations](20261219/foundations.md). These constrain future expansion without requiring implementation of all profiles in the minimum release.

## Implementation invariants (D-27 through D-34)

Apply the [review rule](boundaries.md#review-rule-for-future-changes) when evolving the public API, functional cores, compiler, admission, protocol or custody. Apply the [native profile gates](native-rust.md#before-enabling-a-new-native-profile) before enabling a new execution or storage mode. These obligations preserve the [first-build scope](initial-build.md).
