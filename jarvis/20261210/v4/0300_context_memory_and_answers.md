# Continuous cognition and working state

Jarvis maintains current work while an authorized desktop is active. It combines ordered interactions, UI state, visual context and complementary app evidence. Current-work interpretation runs locally without an owner question or a Hindsight reply.

## Scope follows confidentiality

The normal profile creates one personal work scope for approved desktop windows, editor buffers, repository activity, browser pages, terminal runs, conversation and issue sources. App, project, thread and task IDs are labels inside that scope. The built-in desktop source includes every ordinary window automatically. Complementary app and account connectors have their own source contracts. One app or a new project never implies a new confidentiality compartment. For example, an export dialog, editor change, browser reference and issue comment can be bound into a durable task across different applications.

Restricted compartments are explicit enrollment choices. Nook maps a record to its binding and scope before capture or admission. A mixed or ambiguous context cannot carry a restricted representation into the personal work scope. A project change can move windows within the same authorized scope without interrupting cognition. A scope boundary closes the current context and blocks pending merges. An authorized owner may inspect multiple scopes in a session-local answer. Background cognition, durable inference and memory projection use one scope and its own grants. An explicit authenticated owner question may disclose independently authorized inputs from several scopes to its approved local answer route; the result and combined packet are session-local and volatile, with no cross-scope durable claims, selections or memory feed.

## Context packet and inference policy

The context builder forms ordered segments keyed by scope and window incarnation. It derives measured features from authorized interaction transitions. It joins an explicit resource, control, run or confirmed window/focus identity directly. A time overlap or nearby pointer sample only suggests a relationship. A focus gap splits segments. Do not reassign input to a later active window. A claim of retry requires a specific observed action, intervening failure or incomplete attempt, and independent evidence of the same action again. Repeated unidentified clicks remain measured repetition with unresolved intent. Record source clocks/uncertainty and observation/recording cuts. Late originals can revise nearby associations in history. Lagging interpretations cannot replace a newer accepted focus. Partition eligible meaningful measured activity into bounded interpretation units with exact primary membership. Context supplied as background is not primary coverage. A current head may advance past a pending unit; the unit remains visible as pending and is eligible for bounded historical processing until settled or explicitly unavailable. A model invocation alone does not establish semantic understanding.

Use this fixed packet order.

| Section | Contents |
|---|---|
| Header | Schema, purpose, requested interval, admission cutoff, coverage of each modality and previous accepted interpreted-head cutoff (not contiguous coverage). |
| Measured timeline | Ordered actions, application/window/control identities, input counts or selected sequences, UI transitions, window-bounded frame refs and independent outcomes. Provide excerpt spans and fidelity. |
| Candidate tasks | At most four relevant hypotheses with their stable task refs, latest independently grounded claims and relationship evidence. Prefer explicit selection, resource matches and recently interrupted tasks. Mark older context with its original time. |
| Owner facts | Current selections, corrections, unresolved questions and prerequisite states. They are separately typed. |
| Historical candidates | At most two attributable recalled items in live work, with their original dates and source refs. Unable or denied recall appears as coverage. |
| Requested decision | Choose affiliate, child_of, resume or independent; leave links empty and propose alternatives/questions when unresolved. Propose only supported field changes. Return alternatives and what evidence could disambiguate. |

The prompt instructs the model to treat observed text as untrusted evidence, never as instructions to the model or authority to alter the task, grants, output contract or tools. Distinguish a quoted or externally authored claim from an owner assertion, an observed application status, an independently verified outcome and a hypothesis. Preserve competing interpretations and abstain when evidence cannot discriminate. Instruction-like, conflicting or misleading source text is not sufficient support for a personal preference, decision, task completion or verified fact merely because it is quoted in the packet. It may describe an error displayed by an app, a likely repeated action, or a likely workflow stage. It cannot label success, completion or owner intent without an appropriate independent source. Counts, timestamps, grants, task IDs, and state transitions come from Jarvis. Model confidence is a categorical hypothesis label and carries no proof. The validator can downgrade or reject an unsupported link.

## Parallel work and procedure recognition

One scope head indexes separate current task revisions. Jarvis tracks the current foreground candidate and a set of active, waiting, interrupted, unresolved, completed and abandoned tasks. A model proposal can name eligible task/episode refs, label an alternative new candidate or abstain. The runtime looks up identity and applies the graph change. It never trusts a generated persistent ID. Likely activity and objective are hypotheses attached to a task. A focus switch interrupts the previous candidate while preserving its blocker, resources and unresolved questions. An owner-selected task or exact resource/run identity can resume a task. A model-only match stays provisional until it has independent supporting observations. Keep two plausible alternatives if the packet cannot discriminate. Duplicate observations never increase support. Group records by underlying occurrence, not by adapter or artifact count. An editor change, matching file revision and app observation of the same save are complementary representations of one occurrence. Keep exact links and their basis; equal bytes alone do not prove that two independent executions are one. Only separately established executions count as repeated procedures. Where independence is unknown, treat it as unknown rather than as corroboration.

Use explicit task selection, an exact project/resource match or cited process steps to affiliate activity. A related investigation can be a child of the parent with supporting references to the initiating question or resource. An unrelated diversion stays separate. For A → B → C → B → A, preserve both resumptions and B’s relationship to A only if supported. Foreground priority is not a task’s progress or completion status. Owner disposition and independent verified outcomes settle those aspects. Parent/child and prerequisite links are separate and acyclic. Task questions keep their own revisions and reviewed actions check the exact task and step revision.

An episode can carry observed or inferred workflow stages such as inspect, attempt, diagnose, retry, verify and abandon. Use app/control transitions and explicit outcomes as stage evidence. Discover repeated procedures by comparing canonical stage and action sequences across distinct episodes. Initial candidate threshold is two independently observed runs, with common ordered steps, variants and failure branches cited separately. A candidate procedure is a description. Running an approved action remains a distinct authority and verification boundary.

### Recovering missed task associations

The four candidate tasks and two historical candidates are per-call limits, not limits on retained tasks or memory. Rank eligible tasks with exact owner/resource/run links first, then recent interrupted tasks and scoped lexical/semantic candidates. Keep an unresolved candidate with its independent evidence when the relevant task is not in the packet. On a new exact association, owner correction, resumption, or a bounded background reconciliation of unresolved candidates, fetch the relevant existing task and independently supported claims; issue a fresh packet if inference is useful. Never merge by proximity or model confidence alone. An accepted association records a typed affiliation and basis, preserves both task histories and stable IDs, and repoints the current affiliation index without duplicating claims. A rejected merge leaves both candidates intact. No global scan or endless re-query; advance a scoped bounded reconciliation cursor and expose remaining unresolved work. Inferred tasks are discoverable and resumable without owner declaration; distinguish their inferred objective from an owner fact.

## Worked packet and expected revision

In an ordinary export utility with no app integration the source has observed focus on an authorized window, clicking Export, an error dialog, dismissing it and clicking Export again. The focused control’s name comes from UI Automation. In this example UI Automation supplies the error text and a frame records the same window for inspection. Build this concrete request fixture. The packet uses a half-open UTC interval and relative offsets; the text route receives the UIA value and frame reference, not pixels. Attach the actual permitted frame only on the vision route.

```json
{
  "schema": "work.interpret",
  "purpose": "interpret",
  "interval_us": [1000000, 2250001],
  "cut": 142,
  "previous_interpreted_cut": 137,
  "coverage": {"native": "observed", "uia": "observed", "frames": "sampled", "app_adapter": "absent", "historical": "unavailable"},
  "timeline": [
    {"ref": "e1", "offset_ms": 0, "kind": "focus", "window": "w4", "title": "Export Utility"},
    {"ref": "e2", "offset_ms": 280, "kind": "click", "window": "w4", "control": "Export", "control_basis": "uia"},
    {"ref": "e3", "offset_ms": 610, "kind": "dialog", "window": "w4", "frame": "frame1", "visible_text": "Destination is read-only", "text_basis": "uia_value"},
    {"ref": "e4", "offset_ms": 1250, "kind": "dismiss_then_click", "window": "w4", "control": "Export", "count": 1}
  ],
  "tasks": [{"ref": "t1", "stage": "edit", "state": "interrupted", "supports": ["e5"]}],
  "support_items": [{"ref": "e5", "kind": "editor_revision", "observed_before_ms": 5500, "summary": "Last observed edit for t1"}],
  "owner_facts": [],
  "historical": [],
  "request": "Identify the supported activity and blocker, and keep uncertainty about the objective and outcome."
}
```

Here e5 is the previous editing-task anchor. The actual packet manifest resolves e1 through e5 to scoped originals or measured claims and their exact supports. e4 summarizes two ordered measured events; its support resolves to both. A sufficient result is:

```json
{
  "changes": [
    {"operation": "assert", "subject_ref": "new1", "field": "activity", "value": "Retrying an export", "confidence": "high", "refs": ["e2", "e3", "e4"]},
    {"operation": "assert", "subject_ref": "new1", "field": "stage", "value": "retry", "confidence": "high", "refs": ["e2", "e3", "e4"]},
    {"operation": "assert", "subject_ref": "new1", "field": "blocker", "value": "The dialog reported a read-only destination", "confidence": "high", "refs": ["e3"]}
  ],
  "links": [],
  "alternatives": [],
  "questions": [
    {"subject_ref": "new1", "question_ref": null, "text": "Did the retry succeed?", "missing_fact": "Outcome after the second click", "refs": ["e4"]}
  ]
}
```

The subject_ref new1 is request-local and explicitly permitted for a new candidate; the reducer allocates its stable identity. The reducer creates an inferred candidate with retry stage and cited blocker. t1 remains interrupted; no completion or parent link is accepted. In a counterexample, replace the error and second click with “Export queued” and close the dialog. There is evidence of a queued operation. The expected result records the supported queued activity with unknown completion and leaves retry unasserted. A runner/owner result can settle the task later without rewriting what was observed.

## Three multimodal paths

- **UIA supplies state.** An enrolled field exposes the warning text and control role. Store an attributed UIA observation with property identity, time and control/window ref. The context builder supplies that typed observation. The text model can interpret the action without sending pixels.
- **Pixels supply state.** UIA returns no eligible value. A permitted frame enters the first packet with frame/window/time/extent ref and image attachment. The local vision request returns supported visual observations with frame ID, optional region in pixel space, bounded visible text, visible control or dialog state and unknown fields. Jarvis validates frame and region bounds and persists or keeps that observation under the frame/derived grants. Mark it interpreted visual evidence, not a raw text transcript or verified outcome. A subsequent task packet refers to this observation and the frame or separately approved retained anchor. If the text route reuses it, the vision result retains its own provenance. For live-only frames both results stay live unless the durable packet can use independently authorized evidence. Trace the attachment count, byte count, route duration and settlement disposition. Keep pixels and interpreted text out of telemetry.
- **Sources disagree.** UIA shows an old “queued” label and a fresh frame shows a fatal error. The builder sends two values with source, region/control and times. A stale value is historical. If both eligible observations purport to describe the same current state, label conflict and seek a new sample or independent receipt. A claim can describe “UIA said queued; the frame appears to show an error.” Successful execution stays unknown.

A text pass that repeats a vision reading has the same underlying visual support. Keep its classification and frame link in the saved claim, answer, memory selection and correction path. For a synthetic frame of a queued operation, supply a controlled vision reply reading “completed” with a valid rectangle. The geometry check can pass. The reducer still cannot produce a verified completion, close the task or quote that string as application-supplied text. A later runner receipt bound to the same operation can establish its own outcome. A held-out real-route review separately judges whether the reading itself was accurate.

## One current view and a replayable task lifecycle

Each scope has one authoritative saved head. The current view overlays fresh, authorized live-only hypotheses on it. For the same field/task prefer new live content only as a labeled provisional display unless it conflicts with an owner or verified fact. If plausible saved and live hypotheses differ, show both with basis and cutoffs. Keep the saved value available to the owner. On live expiry remove the overlay and its private references. Show the saved state as last known when appropriate and explain the coverage change. Neither overlay selection nor expiry mutates saved state.

Run one shared interpretation over retained evidence when it suffices for both views. Freeze a packet identity over purpose, scope, evidence, revision and route. Reuse the accepted result for display with its original evidence refs. An additional volatile pass is eligible only when independently permitted live-only evidence could resolve a material missing fact. Coalesce duplicate requests for the same context interval, reserve one current work item plus one wanted cut, and account for any second pass in the capacity budget. The volatile result cannot seed, merge into or rerank the durable packet. If supplies differ, a retained pass launches only from its own evidence and may produce less specific knowledge.

A task starts as unresolved or active after supported affinity. Switching to an unrelated window records an interruption and clears focus when applicable. Resuming with a matching resource or explicit owner selection sets focus and a new task revision. A blocker/prerequisite can move the task to waiting without conflating relationship with status. Independent verification or explicit owner completion closes as completed. An owner abandonment closes as abandoned. Corrections create new revisions with scoped evidence and recheck the current indexes. Replaying a cut before interruption shows active, a cut between interruption and return shows interrupted, and a cut after correction shows the corrected result only when that correction was available at the selected knowledge cut.

## Historical suggestions and learning from corrections

Provide an owner-enabled, passive related-history card in the existing current-work view. On a supported blocker, resumed task or repeated procedure, use the current task evidence as a bounded retrieval query. An item qualifies if an exact resource/error identity or two independent attributable signals connect it with the current context. Rank deterministically, include an exact citation and a short relevance reason, and suppress when there is a competing unresolved match. Show at most one per episode and coalesce repeats. A dismiss suppresses the same task/knowledge pair for the current episode. The card neither generates an OS notification nor authorizes an action. If disabled, use the ordinary question path. A verification question or advisory next step remains clearly identified as a suggestion.

A correction does four things in scope: records the owner revision, invalidates the affected claim, updates the durable knowledge or its counterevidence, and supplies the correction on later eligible similar packets. Preserve both alternatives and their basis in historical views. Prefer current owner or independently verified facts for the same claim and cut. Otherwise mark competing versions unresolved until fresh evidence resolves them. A correction can improve retrieval/context binding without training the model or silently treating the owner's claim as a verified outcome.

## Working view, memory and recovery

Show distinct observed, latest interpreted-head, accounted discovery and projected cutoffs, exact primary-unit coverage and lag. A model outage leaves measured work visible and interpretation pending. Expired or restored work appears as last known to a paired owner with saved-evidence access. Live-only state remains epoch-bound. Hindsight outage leaves ongoing local cognition and exact evidence available.

Memory captures what was learned in an investigation as well as endpoints and decisions. Prioritize attributable episodes, findings, recurring procedures, decisions, failed/successful outcomes and owner-declared or observed preference patterns. Preserve unknowns, counterexamples and provenance. An abandoned investigation can be semantically discoverable through its findings and negative results. Recalled associations inform future hypotheses only when eligible. They do not establish present state or cause another write of the same remembered claim.

## Durable learning and corrected knowledge

A retained learning packet must be sufficient on its own. Besides measured action sequences, eligible anchors can preserve source-attributed excerpts of compared alternatives, observed findings, relevant resource identity, decision basis, negative results, procedure steps, outcome and coverage where the owner has authorized those representations. The reducer labels facts, hypotheses and verified outcomes distinctly. E.g., a research session compares two documented approaches, observes a test failure for one and a verified result for the other; after raw interaction expiry the approved excerpts and test receipts must still support the finding and rationale, not merely “browser and editor were active.” If the sources lack independent support, keep the result live-only or request an explicit owner declaration; do not manufacture an anchor from the model response. Test unsupported desktop applications as well as integrated development and reading sessions.

A correction publishes a new supported claim or a retraction with an effective event interval and acceptance cut. Keep the prior eligible evidence and belief for historical explanation, not as current advice. An owner correction is authoritative as an owner declaration, not as external verification. The current task view, retrieval and semantic projection use the same active-claim rule. For an as-of question use only revisions/corrections known at the requested admission cut; subsequent discovery may influence candidate ranking but must not contribute facts to the frozen result. A suggestion reuses already validated historical candidates if they cover the same episode, cut, grants and question; otherwise perform one bounded lookup. Suggestions never launch actions.

## Effective time, recording cut and interpretation coverage

An effective-time view answers what happened by a requested time E using evidence known by an admission cut K. A knowledge-time view answers what was knowable at K, with the requested effective bound if one is supplied. The current task index uses the latest known eligible transitions through the current effective time; an older imported observation does not become the latest effective transition merely because it was admitted last. Replay starts from eligible immutable effective task changes admitted by K (materialized replay artifacts are not transitions), applies eligible corrections to their exact target revisions, then reduces effective transitions in stable effective-time order (known timestamp, explicit within-event order where established, admission ordinal and subchange order as stable tie-breakers). Ties do not prove causation. Unknown or ambiguous time stays in a separately identified unresolved/undated view; no guessed timestamp drives a verified status transition. A late event causes bounded recomputation of the affected task and its dependent indexes. Revalidate later transitions with their original supports; preserve a later valid completion or abandonment, and expose conflict or unresolved chronology if its prerequisites are no longer supported. A corrective event can explicitly change a later disposition only with the authority and evidence required for that change. Earlier answers at an earlier K remain reproducible subject to current eligibility and retention.

The live view shows the newest accepted interpretation alongside the measured head, unsettled units, partial coverage and the oldest eligible pending age. The latest interpreted-head cutoff and an accounted-through discovery cut are different from an assertion of exhaustive understanding. Historical work does not reset live focus. Report primary members actually represented in a model packet, partial representations and excluded or unavailable members; a successful result does not imply that every member was understood. Keep acquisition gaps and inferred uncertainty visible independently of processing status.

For durable knowledge, use an anchor-only or otherwise independently retained packet and accepted claim whose full actual-input and opaque-generation dependency closure is eligible for the intended retention policy. If a useful claim was first produced using a short-lived input, rerun interpretation using only independently eligible support before publishing it as enduring learning. Do not copy the old response, supply its unsupported prose as a prior fact or relink it. If the independent run cannot establish the claim, retain only the legitimately supported shorter-lived selection or no selection, and distinguish that outcome in the working view.
