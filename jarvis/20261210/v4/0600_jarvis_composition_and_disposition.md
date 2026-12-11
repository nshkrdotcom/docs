# Jarvis implementation map

## Project composition and dependency direction

Keep the current Blitz root workspace and public Mix project at `apps/jarvis/mix.exs`. The four core directories are compile paths of that package. They are not separately started OTP applications today. Keep that packaging choice so the desktop release consumes one Jarvis dependency. Change the internal implementation freely. Maintain a single dependency direction and enforce it with a compile/xref check in both the source checkout and staged package.

| Physical location | New ownership | Allowed project dependencies |
|---|---|---|
| core/jarvis_contracts | Structs, closed command/query variants, adapter behaviours, versioned codecs | Elixir/OTP standard types. No Ecto schemas or host names in public structs. |
| core/jarvis_core | Pure admission, authority, selection, lifecycle, lineage and answer decisions | Contracts. Return values and proposed effects. No clock, process, SQL, HTTP, filesystem or application environment reads. |
| core/jarvis_cognition | Prompt builders, response validators, Inference completion, Req Hindsight adapter | Contracts and core. Adapter wrappers perform I/O outside pure functions. No Repo or Windows dependencies. |
| core/jarvis_runtime | Instance supervision, gate, transactions, Ecto schemas/queries, Oban workers, bounded task execution, public command/query implementation | All three logical layers above. Host functionality only through configured behaviours. |
| apps/jarvis/lib | Jarvis facade, child specification, typed error translation | Runtime. Requiring the package starts no profile or recorder. |
| apps/jarvis/priv/repo/migrations | Versioned journal and Oban migrations | Include in Hex package file allowlist **and** scripts/stage_hex.exs copy list. Locate under the installed app with :code.priv_dir/1. |
| menu-nook/examples/desktop/mix.exs | Release composition and every Windows integration | Jarvis in the default integrated product. No dependency from Jarvis back to Nook. |

## Source-by-source disposition

Names below are the existing module/file suffixes under the corresponding core tree. **Retain** means reuse that behavior and its tests where it fits. **Replace** means move callers to the new API and remove the old active implementation.

| Existing code | Disposition and destination |
|---|---|
| apps/jarvis/lib/jarvis.ex | Replace GenServer call multiplexing with the typed instance facade. Start returns an instance supervisor handle, not the single writer. |
| contracts/Contract, Observation | Replace ad hoc key validators and checkout-specific envelope with versioned contracts, canonical encoders, source records and receipts. Retain bounded input, ID and UTF-8 tests. |
| contracts/Capability, Command, Proposal, Receipt | Replace generic map commands with closed operations and typed results. Keep exact effect target, digest, owner approval, expiry and actual outcomes. |
| contracts/Episode, Host, Host.Activity, Host.Executor | Replace episode DTO and host callback shapes with artifact/episode result, source lease and host behaviour. Remove old polling/scan contracts in the paired implementation. |
| core/Ledger, World, WorldModel | Retire whole-profile maps, tick-driven mutation and aggregate projection. Read committed rows per request. |
| core/Policy, Review, Workflow | Retain pure deny/preview/confirmation semantics where applicable. Replace recipe interpreter and generated-workflow execution with the named capability catalog. Remove the recipe persistence format. |
| world_model/CheckoutWorkspace, OlderHistory, Investigation | Retain pure algorithms for clean epochs, independent history cursor and exact fragment verification. Express inputs as bounded records; journal receipts persist frontiers and attempts. |
| world_model/Acquisition, Evidence, Resources, ResourceHistory | Replace in-ledger read plans, evidence copies and per-project lists with resource revisions, exact citation lookup, manifests and typed source requests. Preserve receipt and stale-binding assertions. |
| world_model/Archive, History, HistorySchedule, Query | Remove hot/cold movers and timer-driven summary/index code. Use indexed keyset queries, FTS5, Oban and projection cursors. |
| world_model/Graph, Context, Continuity, Temporal | Replace custom materialized graph/history with resource associations, episode SQL and engine projections. Keep time uncertainty, source gap and declared-vs-inferred test cases. |
| world_model/Intent, Planning, TaskQuestions, TaskSteps, Resumption, Assistance | Replace task-specific stores and suggestion runtimes with owner assertion revisions, reviewed actions, episode/resumption queries and cited answers. Keep correction precedence, unresolved dispositions and receipts. |
| world_model/WorkMemory, Interpretation, Knowledge | Keep validated citation and input-budget logic, baseline fixtures and fallback behavior. Replace checkout-only ranking, embedded prior summaries and model retry scheduling with bounded multi-pass retrieval and durable worker contracts. |
| world_model/VisualSelection | Replace the metadata-only receipt with a scoped selected media representation when the source can return actual bytes. Preserve inert approval semantics for imports lacking pixels. |
| cognition/Cognition, Request, Route, Backend | Retain local Inference/Ollixir transport and structural result validation. Replace prompt catalog, route selection and unused discovery seam with versioned named operations. Add Hindsight HTTP boundary. |
| runtime/Runtime | Remove the single world writer, live timer, manual retry scheduling and synchronous worker orchestration. Substitute instance-owned OTP supervision, concurrent queries and conditional journal transactions. |
| runtime/Store, Store.Memory, Store.SQLite | Retire generic whole-ledger store contract, in-memory behavioral substitute and archive writer. Use SQLite in transaction tests. |
| runtime/Host.Stream, Host.Presentation | Replace existing volatile frame/lease caches with source leases, scoped query cursors and expiring UI frames. Preserve invalidate-on-pause, disconnect and epoch change. |
| runtime/Diagnostics | Make the ring and counters instance-owned. Keep bounded field allowlists, boot correlation and nonblocking trace. Add operation, source, delivery and generation IDs. Drop fields tied solely to retired internals and assert the new event contract in the same feature change. |

The existing `WorldModel.project`, `Context`, `Continuity`, `Intent`, `Interpretation` and `Cognition` code are concrete candidates for reusing evidence binding, interpretation validation and task continuity. Keep pure functions that fit the new contracts. Replace coarse activity inputs, ledger-backed projection and bespoke schedules with ordered native observations, scoped working revisions, Oban delivery and a local Completion call. Current-work interpretation remains a Jarvis responsibility.

## Existing cognitive behavior to preserve

The reviewed Jarvis code is at `0a665c6`. Replace its persistence and public shape together with the desktop caller. Preserve the behavior of the following functions where it expresses the product’s requirements. The following commitments determine replacement coverage. Build a small expected-input/result fixture at each target boundary before replacing that behavior. Review any additional behavior discovered in existing tests before removing its assertion.

| Current code and behavior | Target equivalent and regression |
|---|---|
| `Intent.apply/4` has explicit goal/task status, revision-checked edits, one owner selection and corrections. | Put owner intent and selection in revisioned scoped declarations. Preserve completed/abandoned versus interrupted, and reject stale edits. Model confidence cannot change an owner assertion. |
| `Planning.revise/6` and `for_task/3` validate acyclic prerequisites, compute advisory readiness and link progress to evidence. | Keep revision-checked prerequisites distinct from inferred parent links. Preserve evidence-backed blockers, progress and readiness. Verify a waiting task only becomes ready with the prerequisite’s supported completion. |
| `TaskQuestions.project/3`, `TaskSteps.bind/4` and `check/3` distinguish open, deferred and resolved questions, correlate actual acquisition and guard step revisions. | Retain task-specific questions including unresolved model suggestions. Bind actions to exact current question/task/action revisions. A sibling edit or changed question invalidates only the relevant review. |
| `Resumption.project/3` links recent episodes, relevant resource excerpts, task questions and readiness to exact retained evidence. | Request a task-specific packet alongside the scope head. A → B → C → B → A must retain both resumptions and relevant evidence. Expose gaps where a new episode cannot be affiliated. |
| `Continuity.question_groups/3` compacts identical untouched questions with identical evidence for presentation. | Reuse the pure grouping rule if the UI groups duplicates. Separate authority, answers and IDs survive grouping; an edit or new acquisition breaks equivalence. This function does not implement task continuity by itself. |
| `Context.compile/1` admits concrete revisions, scan freshness and selected context; `Interpretation.reconcile/3` grounds model hypotheses in the supplied packet. | Carry the actual supporting excerpts, freshness/coverage and origin into the frozen scoped context packet. Preserve rejection of stale/missing evidence and unsupported model claims. Drop the old whole-ledger map and fixed latest-one-per-kind policy. |
| `WorkMemory`, `History` and `Temporal` provide bounded history, ordered coverage and current-versus-historical distinctions. | Use SQL/research cursors and exact original IDs to recover supported chronology. Preserve query cutoff, inferred-versus-verified discrimination and prior working-state history. |

## Consumers, fixtures and removal

Rewrite **both** the Nook desktop caller and the checked-in live consumer in the same release pair. `connect_source/ingest_batch` becomes lease/read/admit. `history/work_threads/work_evidence` become typed queries. `ask_work/work_answer` become an owner request and poll. Project, intent, correction, review, pause, forget and grant APIs become commands. Replace `tick` and public internal-job controls with normal supervisors, a test clock and status/operation queries. Old specialized schedule/proposal/card APIs leave the new facade. Generic Nook and status provider calls remain supported independently. The rewrite is a breaking public-package revision; release the new facade and its callers as one exact build pair.

Keep the root Blitz workspace, Weld, maintainer tooling and package staging. Keep the consumer example only as a real API use example. Remove redundant smoke and wall-clock harnesses that do not assert behavior. Preserve focused, explicitly selected real-dependency and sustained-operation tests for actual capability and resource questions. Put surviving behavior assertions in the owning project's async ExUnit tests.

## Behavioral preservation acceptance

Before removing a cognitive implementation, map its externally meaningful behavior to a target contract and retain a minimal characterization assertion against that behavior. The replacement does not define the preservation set by omission. Exercise inferred and declared task identity, completion versus abandonment, prerequisite and question revisions, interruption/resumption, independent evidence and historical correction replay. If a behavior cannot be preserved as designed, record the exact proposed change and obtain owner acceptance before removing the corresponding assertion. Avoid retaining obsolete storage machinery solely to preserve a behavior that the new journal and reducer can implement.

Preserve behavioral distinctions while replacing machinery: measured versus interpreted coverage, unresolved versus independently supported affiliation, effective event chronology versus recorded knowledge, and ordinary expiry versus explicit forgetting. Reuse current task/history/reconciliation behavior where it satisfies these contracts. The interpretation and metadata indexes are persistence details of the existing context, runtime and maintenance responsibilities; no independent task engine, scheduler or memory service is introduced. A preservation test must compare the actual behavior rather than treating a narrower implementation as its own acceptance criterion.
