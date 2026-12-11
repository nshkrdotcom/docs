# SQLite journal

Apply the SQL below in an Ecto migration (one statement per execute call, retaining trigger bodies). Create the Oban tables in the next migration using the selected library. Configure foreign keys on **every connection**. Use WAL, synchronous FULL and immediate writer transactions on a local disk. One profile per file, one application instance holding the OS profile lock. The marker DB from the dependency trial is independent of this schema.

```sql
PRAGMA foreign_keys=ON;
CREATE TABLE profile (
 singleton INTEGER PRIMARY KEY CHECK(singleton=1), profile_id TEXT NOT NULL UNIQUE,
 store_id TEXT NOT NULL, gate_epoch INTEGER NOT NULL CHECK(gate_epoch>0),
 guard_token TEXT NOT NULL, config_rev INTEGER NOT NULL CHECK(config_rev>0),
 config_digest BLOB NOT NULL CHECK(length(config_digest)=32),
 mode TEXT NOT NULL CHECK(mode IN ('disarmed','ready','maintenance','faulted'))
) STRICT;
CREATE TABLE scope (
 id TEXT PRIMARY KEY, epoch INTEGER NOT NULL CHECK(epoch>0),
 state TEXT NOT NULL CHECK(state IN ('enabled','blocked','retired'))
) STRICT;
CREATE TABLE binding (
 scope TEXT NOT NULL REFERENCES scope(id), id TEXT NOT NULL, adapter TEXT NOT NULL,
 locator_ref TEXT NOT NULL, policy_rev INTEGER NOT NULL CHECK(policy_rev>0),
 rules TEXT NOT NULL CHECK(json_valid(rules)), enabled INTEGER NOT NULL CHECK(enabled IN (0,1)),
 PRIMARY KEY(scope,id)
) STRICT;
CREATE TABLE stream (
 scope TEXT NOT NULL, source TEXT NOT NULL, id TEXT NOT NULL,
 writer_generation INTEGER NOT NULL DEFAULT 0 CHECK(writer_generation>=0),
 next_seq INTEGER NOT NULL DEFAULT 1 CHECK(next_seq>0), checkpoint BLOB,
 retired_through INTEGER NOT NULL DEFAULT 0 CHECK(retired_through>=0 AND retired_through<next_seq),
 PRIMARY KEY(scope,source,id), FOREIGN KEY(scope,source) REFERENCES binding(scope,id)
) STRICT;
CREATE TABLE artifact (
 ord INTEGER PRIMARY KEY AUTOINCREMENT, scope TEXT NOT NULL REFERENCES scope(id),
 id TEXT NOT NULL UNIQUE, kind TEXT NOT NULL, version INTEGER NOT NULL CHECK(version>0),
 origin TEXT NOT NULL CHECK(origin IN ('observed','declared','derived','inferred','verified')),
 occurred_us INTEGER, recorded_us INTEGER NOT NULL,
 source TEXT, native_key BLOB, native_rev BLOB, digest BLOB NOT NULL CHECK(length(digest)=32),
 CHECK((source IS NULL AND native_key IS NULL AND native_rev IS NULL) OR
       (source IS NOT NULL AND native_key IS NOT NULL AND native_rev IS NOT NULL)),
 UNIQUE(scope,id), UNIQUE(scope,source,native_key,native_rev),
 FOREIGN KEY(scope,source) REFERENCES binding(scope,id)
) STRICT;
CREATE INDEX artifact_time ON artifact(scope,occurred_us,id);
CREATE INDEX artifact_cut ON artifact(scope,ord);
CREATE TABLE part (
 scope TEXT NOT NULL, artifact TEXT NOT NULL, key TEXT NOT NULL, media TEXT NOT NULL,
 fidelity TEXT NOT NULL CHECK(fidelity IN ('bytes','source_text','partial','redacted','derived')),
 digest BLOB NOT NULL CHECK(length(digest)=32), bytes BLOB NOT NULL, extent TEXT CHECK(json_valid(extent)),
 PRIMARY KEY(scope,artifact,key), FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id) ON DELETE CASCADE
) STRICT;
CREATE TABLE receipt (
 scope TEXT NOT NULL, source TEXT NOT NULL, stream TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0),
 end_seq INTEGER NOT NULL CHECK(end_seq>=seq), digest BLOB, artifact TEXT,
 state TEXT NOT NULL CHECK(state IN ('accepted','gap','retired')),
 CHECK((state='accepted' AND artifact IS NOT NULL AND seq=end_seq AND digest IS NOT NULL AND length(digest)=32)
    OR (state='gap' AND artifact IS NULL AND digest IS NOT NULL AND length(digest)=32)
    OR (state='retired' AND artifact IS NULL AND digest IS NULL)),
 PRIMARY KEY(scope,source,stream,seq),
 FOREIGN KEY(scope,source,stream) REFERENCES stream(scope,source,id),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id)
) STRICT;
CREATE TABLE duplicate_position (
 scope TEXT NOT NULL, source TEXT NOT NULL, stream TEXT NOT NULL, seq INTEGER NOT NULL,
 PRIMARY KEY(scope,source,stream,seq),
 FOREIGN KEY(scope,source,stream,seq) REFERENCES receipt(scope,source,stream,seq) ON DELETE CASCADE
) STRICT;
CREATE TABLE batch_ack (
 scope TEXT NOT NULL, source TEXT NOT NULL, stream TEXT NOT NULL, first_seq INTEGER NOT NULL,
 end_seq INTEGER NOT NULL CHECK(end_seq>=first_seq), digest BLOB CHECK(digest IS NULL OR length(digest)=32),
 PRIMARY KEY(scope,source,stream,first_seq),
 FOREIGN KEY(scope,source,stream) REFERENCES stream(scope,source,id)
) STRICT;
CREATE TABLE gap (
 scope TEXT NOT NULL, source TEXT NOT NULL, stream TEXT NOT NULL, seq INTEGER NOT NULL,
 start_us INTEGER, end_us INTEGER, reason TEXT NOT NULL, detail TEXT NOT NULL CHECK(json_valid(detail)),
 PRIMARY KEY(scope,source,stream,seq),
 FOREIGN KEY(scope,source,stream,seq) REFERENCES receipt(scope,source,stream,seq),
 CHECK(start_us IS NULL OR end_us IS NULL OR start_us<=end_us)
) STRICT;
CREATE TABLE tombstone (
 scope TEXT NOT NULL, source TEXT NOT NULL, native_key BLOB NOT NULL, native_rev BLOB NOT NULL,
 reason TEXT NOT NULL DEFAULT 'forgotten' CHECK(reason IN ('forgotten','expired')),
 PRIMARY KEY(scope,source,native_key,native_rev), FOREIGN KEY(scope,source) REFERENCES binding(scope,id)
) STRICT;
CREATE TRIGGER tombstone_no_downgrade BEFORE UPDATE OF reason ON tombstone
 WHEN OLD.reason='forgotten' AND NEW.reason<>'forgotten'
 BEGIN SELECT RAISE(ABORT,'forget_marker_immutable'); END;
CREATE TRIGGER tombstone_no_replace_downgrade BEFORE INSERT ON tombstone
 WHEN NEW.reason='expired' AND EXISTS (
   SELECT 1 FROM tombstone WHERE scope=NEW.scope AND source=NEW.source
    AND native_key=NEW.native_key AND native_rev=NEW.native_rev AND reason='forgotten')
 BEGIN SELECT RAISE(ABORT,'forget_marker_immutable'); END;
CREATE TABLE resource_member (
 scope TEXT NOT NULL, resource_id TEXT NOT NULL, artifact TEXT NOT NULL,
 relation TEXT NOT NULL, basis TEXT, PRIMARY KEY(scope,resource_id,artifact,relation),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id) ON DELETE CASCADE,
 FOREIGN KEY(scope,basis) REFERENCES artifact(scope,id) ON DELETE CASCADE
) STRICT;
CREATE TABLE owner_version (
 scope TEXT NOT NULL, subject TEXT NOT NULL, rev INTEGER NOT NULL CHECK(rev>0),
 artifact TEXT NOT NULL, target TEXT, status TEXT NOT NULL,
 PRIMARY KEY(scope,subject,rev), UNIQUE(scope,artifact),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id) ON DELETE CASCADE,
 FOREIGN KEY(scope,target) REFERENCES artifact(scope,id)
) STRICT;
CREATE TABLE input (
 scope TEXT NOT NULL, consumer TEXT NOT NULL, original TEXT NOT NULL,
 PRIMARY KEY(scope,consumer,original), FOREIGN KEY(scope,consumer) REFERENCES artifact(scope,id) ON DELETE CASCADE,
 FOREIGN KEY(scope,original) REFERENCES artifact(scope,id)
) STRICT;
CREATE INDEX reverse_inputs ON input(scope,original,consumer);
CREATE TRIGGER input_order BEFORE INSERT ON input
 WHEN (SELECT ord FROM artifact WHERE scope=NEW.scope AND id=NEW.original)>=
      (SELECT ord FROM artifact WHERE scope=NEW.scope AND id=NEW.consumer)
 BEGIN SELECT RAISE(ABORT,'input_order'); END;
CREATE TRIGGER input_immutable BEFORE UPDATE ON input BEGIN SELECT RAISE(ABORT,'immutable_input'); END;
CREATE TABLE support (
 scope TEXT NOT NULL, consumer TEXT NOT NULL, claim TEXT NOT NULL, original TEXT NOT NULL, part TEXT NOT NULL,
 lo INTEGER NOT NULL CHECK(lo>=0), hi INTEGER NOT NULL CHECK(hi>lo),
 PRIMARY KEY(scope,consumer,claim,original,part,lo,hi),
 FOREIGN KEY(scope,consumer,original) REFERENCES input(scope,consumer,original) ON DELETE CASCADE,
 FOREIGN KEY(scope,original,part) REFERENCES part(scope,artifact,key)
) STRICT;
CREATE TRIGGER support_bounds BEFORE INSERT ON support
 WHEN NEW.hi>(SELECT length(bytes) FROM part WHERE scope=NEW.scope AND artifact=NEW.original AND key=NEW.part)
 BEGIN SELECT RAISE(ABORT,'support_bounds'); END;
CREATE TRIGGER support_immutable BEFORE UPDATE ON support BEGIN SELECT RAISE(ABORT,'immutable_support'); END;
CREATE TABLE stage_cursor (
 scope TEXT NOT NULL REFERENCES scope(id), stage TEXT NOT NULL, version TEXT NOT NULL,
 wanted INTEGER NOT NULL CHECK(wanted>=0), scanned INTEGER NOT NULL CHECK(scanned BETWEEN 0 AND wanted),
 PRIMARY KEY(scope,stage,version)
) STRICT;
CREATE TABLE work (
 scope TEXT NOT NULL REFERENCES scope(id), id TEXT NOT NULL, logical_key TEXT NOT NULL,
 kind TEXT NOT NULL, store_id TEXT NOT NULL, gate_epoch INTEGER NOT NULL, scope_epoch INTEGER NOT NULL,
 config_rev INTEGER NOT NULL, target TEXT, manifest TEXT, result TEXT, job_id INTEGER,
 state TEXT NOT NULL CHECK(state IN ('queued','accepted','skipped','failed','invalidated')),
 CHECK((state='accepted')=(result IS NOT NULL)),
 PRIMARY KEY(scope,id), UNIQUE(scope,logical_key),
 FOREIGN KEY(scope,target) REFERENCES artifact(scope,id),
 FOREIGN KEY(scope,manifest) REFERENCES artifact(scope,id),
 FOREIGN KEY(scope,result) REFERENCES artifact(scope,id)
) STRICT;
CREATE INDEX work_pending ON work(scope,state,kind);
CREATE TABLE attempt (
 scope TEXT NOT NULL, id TEXT NOT NULL, work_id TEXT NOT NULL, job_id INTEGER,
 state TEXT NOT NULL CHECK(state IN ('prepared','issued','completed','unknown','abandoned')),
 outcome TEXT, started_us INTEGER NOT NULL, ended_us INTEGER,
 PRIMARY KEY(scope,id), FOREIGN KEY(scope,work_id) REFERENCES work(scope,id) ON DELETE CASCADE
) STRICT;
CREATE UNIQUE INDEX attempt_work_identity ON attempt(scope,work_id,id);
CREATE TABLE active_attempt (
 scope TEXT NOT NULL, work_id TEXT NOT NULL, attempt_id TEXT NOT NULL,
 PRIMARY KEY(scope,work_id),
 FOREIGN KEY(scope,work_id,attempt_id) REFERENCES attempt(scope,work_id,id) ON DELETE CASCADE
) STRICT;
CREATE UNIQUE INDEX accepted_once ON attempt(scope,work_id) WHERE outcome='accepted';
CREATE TABLE generation (
 scope TEXT NOT NULL REFERENCES scope(id), id TEXT NOT NULL, engine TEXT NOT NULL,
 fingerprint TEXT NOT NULL, scope_epoch INTEGER NOT NULL, partition_id TEXT NOT NULL, cut INTEGER NOT NULL CHECK(cut>=0),
 state TEXT NOT NULL CHECK(state IN ('building','ready','dirty','retiring','retired')),
 selected INTEGER NOT NULL CHECK(selected IN (0,1)), PRIMARY KEY(scope,id), CHECK(selected=0 OR state='ready')
) STRICT;
CREATE UNIQUE INDEX selected_generation ON generation(scope,engine,partition_id) WHERE selected=1;
CREATE TABLE feed (
 scope TEXT NOT NULL, generation TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0),
 selection_key TEXT NOT NULL, artifact TEXT, external_id TEXT, operation TEXT,
 state TEXT NOT NULL CHECK(state IN ('pending','issued','applied','unknown','withdrawn')),
 CHECK(state='withdrawn' OR (artifact IS NOT NULL AND external_id IS NOT NULL)),
 PRIMARY KEY(scope,generation,seq), UNIQUE(scope,generation,external_id),
 FOREIGN KEY(scope,generation) REFERENCES generation(scope,id),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id)
) STRICT;
CREATE INDEX feed_selection ON feed(scope,selection_key,generation,seq);
CREATE TABLE selection_state (
 scope TEXT NOT NULL REFERENCES scope(id), selection_key TEXT NOT NULL,
 revision INTEGER NOT NULL CHECK(revision>0), artifact TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('current','superseded','retracted')),
 decision_artifact TEXT NOT NULL, decision_ord INTEGER NOT NULL CHECK(decision_ord>0),
 PRIMARY KEY(scope,selection_key,revision), UNIQUE(scope,artifact),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id),
 FOREIGN KEY(scope,decision_artifact) REFERENCES artifact(scope,id)
) STRICT;
CREATE UNIQUE INDEX selection_current ON selection_state(scope,selection_key) WHERE state='current';

CREATE TABLE generation_use (
 scope TEXT NOT NULL, consumer TEXT NOT NULL, generation TEXT NOT NULL, cut INTEGER NOT NULL,
 PRIMARY KEY(scope,consumer,generation), FOREIGN KEY(scope,consumer) REFERENCES artifact(scope,id) ON DELETE CASCADE,
 FOREIGN KEY(scope,generation) REFERENCES generation(scope,id)
) STRICT;
CREATE TABLE working_head (
 scope TEXT PRIMARY KEY REFERENCES scope(id),
 measured TEXT, interpreted TEXT,
 measured_through INTEGER NOT NULL DEFAULT 0 CHECK(measured_through>=0),
 interpreted_through INTEGER NOT NULL DEFAULT 0 CHECK(interpreted_through BETWEEN 0 AND measured_through),
 revision INTEGER NOT NULL DEFAULT 0 CHECK(revision>=0),
 FOREIGN KEY(scope,measured) REFERENCES artifact(scope,id),
 FOREIGN KEY(scope,interpreted) REFERENCES artifact(scope,id),
 CHECK((measured IS NULL)=(measured_through=0)),
 CHECK((interpreted IS NULL)=(interpreted_through=0))
) STRICT;
CREATE TABLE interpretation_unit (
 scope TEXT NOT NULL REFERENCES scope(id), unit_ord INTEGER NOT NULL CHECK(unit_ord>0),
 first_ord INTEGER NOT NULL CHECK(first_ord>0), last_ord INTEGER NOT NULL CHECK(last_ord>=first_ord AND last_ord<unit_ord),
 member_count INTEGER NOT NULL CHECK(member_count>0),
 manifest TEXT, result TEXT,
 state TEXT NOT NULL CHECK(state IN ('pending','processed','partial','excluded','unavailable')),
 reason TEXT NOT NULL,
 PRIMARY KEY(scope,unit_ord),
 FOREIGN KEY(scope,manifest) REFERENCES artifact(scope,id),
 FOREIGN KEY(scope,result) REFERENCES artifact(scope,id),
 CHECK((state IN ('processed','partial'))=(result IS NOT NULL)),
 CHECK(state NOT IN ('pending','processed','partial') OR manifest IS NOT NULL)
) STRICT;
CREATE INDEX interpretation_pending ON interpretation_unit(scope,state,unit_ord);
CREATE TRIGGER interpretation_unit_insert BEFORE INSERT ON interpretation_unit
 WHEN (NEW.manifest IS NOT NULL AND
       (SELECT ord FROM artifact WHERE scope=NEW.scope AND id=NEW.manifest) IS NOT NEW.unit_ord)
   OR (NEW.result IS NOT NULL AND
       (SELECT ord FROM artifact WHERE scope=NEW.scope AND id=NEW.result)<=NEW.unit_ord)
 BEGIN SELECT RAISE(ABORT,'interpretation_unit_order'); END;
CREATE TRIGGER interpretation_unit_update BEFORE UPDATE ON interpretation_unit
 WHEN NEW.scope<>OLD.scope OR NEW.unit_ord<>OLD.unit_ord
   OR NEW.first_ord<>OLD.first_ord OR NEW.last_ord<>OLD.last_ord OR NEW.member_count<>OLD.member_count
   OR (NEW.manifest IS NOT NULL AND
       (SELECT ord FROM artifact WHERE scope=NEW.scope AND id=NEW.manifest) IS NOT NEW.unit_ord)
   OR (NEW.result IS NOT NULL AND
       (SELECT ord FROM artifact WHERE scope=NEW.scope AND id=NEW.result)<=NEW.unit_ord)
 BEGIN SELECT RAISE(ABORT,'interpretation_unit_order'); END;
CREATE TABLE task_revision (
 scope TEXT NOT NULL REFERENCES scope(id), task TEXT NOT NULL,
 revision INTEGER NOT NULL CHECK(revision>0), artifact TEXT NOT NULL,
 PRIMARY KEY(scope,task,revision), UNIQUE(scope,artifact),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id) ON DELETE CASCADE
) STRICT;
CREATE TABLE current_task (
 scope TEXT NOT NULL REFERENCES scope(id),
 task TEXT NOT NULL,
 revision INTEGER NOT NULL CHECK(revision>0),
 status TEXT NOT NULL CHECK(status IN ('active','waiting','interrupted','unresolved','completed','abandoned')),
 parent_task TEXT, closure_artifact TEXT,
 PRIMARY KEY(scope,task),
 FOREIGN KEY(scope,task,revision) REFERENCES task_revision(scope,task,revision) DEFERRABLE INITIALLY DEFERRED,
 CHECK((status IN ('completed','abandoned'))=(closure_artifact IS NOT NULL)),
 FOREIGN KEY(scope,closure_artifact) REFERENCES artifact(scope,id),
 FOREIGN KEY(scope,parent_task) REFERENCES current_task(scope,task) DEFERRABLE INITIALLY DEFERRED,
 CHECK(parent_task IS NULL OR parent_task<>task)
) STRICT;
CREATE TABLE current_task_claim (
 scope TEXT NOT NULL, task TEXT NOT NULL, claim TEXT NOT NULL,
 artifact TEXT NOT NULL,
 PRIMARY KEY(scope,task,claim),
 FOREIGN KEY(scope,task) REFERENCES current_task(scope,task) ON DELETE CASCADE,
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id)
) STRICT;
CREATE INDEX current_claims_by_artifact ON current_task_claim(scope,artifact);
CREATE TABLE task_focus (
 scope TEXT PRIMARY KEY REFERENCES scope(id), task TEXT NOT NULL, basis TEXT NOT NULL,
 FOREIGN KEY(scope,task) REFERENCES current_task(scope,task),
 FOREIGN KEY(scope,basis) REFERENCES artifact(scope,id)
) STRICT;
CREATE TABLE task_prerequisite (
 scope TEXT NOT NULL, task TEXT NOT NULL, prerequisite TEXT NOT NULL, basis TEXT NOT NULL,
 PRIMARY KEY(scope,task,prerequisite), CHECK(task<>prerequisite),
 FOREIGN KEY(scope,task) REFERENCES current_task(scope,task),
 FOREIGN KEY(scope,prerequisite) REFERENCES current_task(scope,task),
 FOREIGN KEY(scope,basis) REFERENCES artifact(scope,id)
) STRICT;
CREATE TABLE task_question_head (
 scope TEXT NOT NULL, task TEXT NOT NULL, question TEXT NOT NULL,
 revision INTEGER NOT NULL CHECK(revision>0),
 status TEXT NOT NULL CHECK(status IN ('open','deferred','resolved')), artifact TEXT NOT NULL,
 PRIMARY KEY(scope,question),
 FOREIGN KEY(scope,task) REFERENCES current_task(scope,task),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id)
) STRICT;
CREATE TABLE evidence_origin (
 scope TEXT NOT NULL, artifact TEXT NOT NULL, binding TEXT NOT NULL,
 origin_domain TEXT NOT NULL, first_pos INTEGER NOT NULL CHECK(first_pos>=0),
 last_pos INTEGER NOT NULL CHECK(last_pos>=first_pos),
 occurrence_key BLOB CHECK(occurrence_key IS NULL OR length(occurrence_key)=32),
 from_us INTEGER, until_us INTEGER,
 PRIMARY KEY(scope,artifact,binding,origin_domain,first_pos),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id) ON DELETE CASCADE,
 FOREIGN KEY(scope,binding) REFERENCES binding(scope,id),
 CHECK(from_us IS NULL OR until_us IS NULL OR from_us<until_us)
) STRICT;
CREATE INDEX origin_range ON evidence_origin(scope,binding,origin_domain,first_pos,last_pos);
CREATE INDEX origin_occurrence ON evidence_origin(scope,binding,occurrence_key);
CREATE INDEX origin_time ON evidence_origin(scope,binding,from_us,until_us);
CREATE TABLE origin_block (
 scope TEXT NOT NULL, binding TEXT NOT NULL, id TEXT NOT NULL,
 origin_domain TEXT, first_pos INTEGER, last_pos INTEGER,
 occurrence_key BLOB CHECK(occurrence_key IS NULL OR length(occurrence_key)=32),
 from_us INTEGER, until_us INTEGER,
 PRIMARY KEY(scope,binding,id),
 FOREIGN KEY(scope,binding) REFERENCES binding(scope,id),
 CHECK((origin_domain IS NULL AND first_pos IS NULL AND last_pos IS NULL) OR
       (origin_domain IS NOT NULL AND first_pos IS NOT NULL AND last_pos IS NOT NULL AND last_pos>=first_pos AND first_pos>=0)),
 CHECK((from_us IS NULL AND until_us IS NULL) OR (from_us IS NOT NULL AND until_us IS NOT NULL AND from_us<until_us)),
 CHECK((origin_domain IS NOT NULL)+(occurrence_key IS NOT NULL)+(from_us IS NOT NULL)=1)
) STRICT;
CREATE TABLE retention_policy (
 scope TEXT NOT NULL REFERENCES scope(id), class TEXT NOT NULL,
 revision INTEGER NOT NULL CHECK(revision>0),
 ttl_us INTEGER CHECK(ttl_us>0), byte_budget INTEGER CHECK(byte_budget>0),
 cap_mode TEXT NOT NULL CHECK(cap_mode IN ('pause','rolling')),
 PRIMARY KEY(scope,class)
) STRICT;
CREATE TABLE retention_entry (
 scope TEXT NOT NULL, artifact TEXT NOT NULL, class TEXT NOT NULL,
 policy_revision INTEGER NOT NULL CHECK(policy_revision>0),
 expires_us INTEGER, pinned INTEGER NOT NULL CHECK(pinned IN (0,1)),
 bytes INTEGER NOT NULL CHECK(bytes>=0),
 PRIMARY KEY(scope,artifact),
 FOREIGN KEY(scope,artifact) REFERENCES artifact(scope,id) ON DELETE CASCADE,
 FOREIGN KEY(scope,class) REFERENCES retention_policy(scope,class)
) STRICT;
CREATE INDEX retention_due ON retention_entry(scope,class,expires_us) WHERE pinned=0;
CREATE TABLE operation (
 id TEXT PRIMARY KEY, kind TEXT NOT NULL, scope TEXT REFERENCES scope(id), owner_key BLOB NOT NULL,
 digest BLOB, phase TEXT NOT NULL, guard_next TEXT, payload BLOB, result_ref TEXT, updated_us INTEGER NOT NULL
) STRICT;
CREATE VIRTUAL TABLE search_fts USING fts5(scope UNINDEXED,artifact UNINDEXED,part UNINDEXED,body,tokenize='unicode61');
```

## Working state and knowledge selection

Use the existing artifact, part, input and support tables for `context.measured`, `work.interpretation` and `memory.selection`. The part stores a bounded typed versioned body and explicit cutoff. Use input edges for all retained inputs actually consulted, including any prior claims or passages supplied to produce the particular output. Latest task state indexes independent artifacts. Its index, stale-write comparison and unsupplied prior claims do not create semantic dependencies. Use generation_use for opaque engine inputs. Use support edges for the specific evidence anchors shown to the owner. No durable row contains a live-only event body or a derivative based on one.

Maintain the single mutable `working_head` row per scope. A measured advance can move its pointer and cutoff forward independently. An accepted current-head interpretation compares the preceding interpreted pointer/revision and frozen owner inputs under the current fence. Historical backfill and independent rederivation settle their own fenced work and eligible input manifest, not a CAS on the latest live head; any task changes enter effective replay. Assert the proposed cutoff is within measured_through and greater than the preceding interpreted cutoff. Corrections to an already interpreted ordinal invalidate that head before recomputing it. Recheck the precise inputs; a newer observation by itself is not a reason to discard a still-relevant result. Atomically publish the new pointer, revision and inferred artifact. `working_head` is an index over accepted artifacts; interpreted_through is the cutoff of its latest accepted result, not a contiguous coverage frontier. Read historical state with the requested observed interval and admission cutoff from immutable artifacts. Backfill may add history without altering the working head.

During the measured-stage scan, assign each eligible primary measured feature member to one bounded `interpretation_unit` for its discovery pass. Commit the unit, its immutable measured membership artifact and cursor advance together. unit_ord equals that membership artifact's journal ordinal; first_ord/last_ord are the enclosing primary-member ordinal bounds, not proof of dense membership; member_count counts the actual primary members recorded in the manifest. Supplemental context can recur but never counts twice as a primary member. A superseding measurement or corrected membership creates a new unit and invalidates the old coverage as needed; the transaction verifies active primary membership is unambiguous. The existing discovery and interpretation work keys use that unit identity. Split oversized units before sealing; if a later packet cannot represent all primary members, settle partial only with exact represented and omitted primary membership/reasons in its accepted artifact. Create a pending successor for still-eligible omitted members in the same transaction. The successor takes accounting responsibility for only the unsettled members, not the represented subset; historical unit records remain inspectable but current coverage counts the active member dispositions once. An omitted ineligible member has a controlled unavailable disposition, not a successor. Corrections and invalidation use the same accounting rule. Pending survives request coalescing, focus changes, retries and restart. A processed unit means its recorded primary members were represented in an accepted interpretation, not that every member yielded a correct claim. Partial records identify omissions and representation limits. Excluded/unavailable are controlled dispositions (ineligible, source gap, expired, revoked, declared unsupported, etc.), not successful understanding. Use a result only for accepted processed/partial units; reason and exact counts are validated in the application. Current coverage enumerates outstanding units and gaps within the requested cut independently of the head. Discovery's scanned cut proves accounting only for scanned eligible kinds, never successful inference. Do not advance the scan past unrecorded eligible members. Mark invalidated or expired coverage before clearing manifest/result refs; retain only authorized minimal gap metadata, or clear it on forget/revocation as required. Live-only units use the same semantics in RAM without durable rows.

Store immutable `task.revision` artifacts with task ID, monotone revision and a closed record kind: effective change or materialized replay. An effective change contains effective event time (or explicit unknown/uncertain time), observation basis, origin, transition, changed claim IDs and relationship changes. A materialized replay records the effective/knowledge bounds, applicable change refs and resulting current index state; it is not a further effective transition and must never be replayed as one. Use the same task revision table and sequence for both kinds. Owner dispositions are effective at their authorized event time; backdating requires an explicit supported correction, not a new admission timestamp. Focus changes and question revisions use distinct typed artifacts. The runtime appends its task_revision index and updates the head and affected task revisions in one transaction. Revision sequence is one per task. Reuse neither removed IDs nor old revision numbers after correction or expiry. Index latest accepted task/claim/focus/question pointers. Keep owner-declared prerequisites in task_prerequisite with exact authority and readiness evidence. Validate acyclicity separately for parent and prerequisite edges against the current graph inside the write transaction. Leave ambiguous candidate links as claims with separate IDs. Completion and abandonment each require a closure artifact with their own basis. Completion requires verified outcome or owner declaration. Abandonment requires an owner disposition. Timeout or focus loss leaves work interrupted, waiting or unresolved. Delete or repoint affected indexes before removing their supporting artifacts.

For as-of task state freeze two bounds: effective time E (when the state is requested) and admission ordinal K (which accepted facts may participate). Filter by K and current authority/expiry first. Resolve eligible correction/retraction decisions admitted by K against their exact target change/claim revision; then replay the surviving effective changes (never materialized replay artifacts as events) through E in ascending known effective time, explicit within-event order where available, admission ordinal and subchange order. Tie-breaking is deterministic, not evidence of causality. Unknown/ambiguous effective times remain undated/unresolved and cannot silently set a verified terminal state. For a pure knowledge-cut request use the requested interval end or an explicit unbounded effective view, retaining the same ordering and unknown-time treatment. A late earlier transition cannot replace a later still-supported completion/abandonment by virtue of its admission ordinal. Revalidate the affected suffix and preserve subsequent valid changes; mark unsupported transitions unresolved instead of inventing an ordering. The materialized current index points to an accepted replay revision computed from the eligible effective sequence, not blindly to the last arriving event; store the replay bounds and actual inputs in its artifact. Recompute dependent task/focus/claim/question/prerequisite indexes atomically, with stale-write and scope checks. Reuse a cached materialized replay only if its bounds, input closure and eligibility match; otherwise replay eligible effective changes in bounded pages, expose incomplete history if necessary, and do not publish a complete state from an incomplete suffix. A snapshot is a rebuildable index over accepted changes and independently supported claims, not an input of the next transition merely because it is the previous head. Earlier frozen K does not see later corrections, subject to current restrictions. Question resolution and step review bind to the exact task and question versions.

On admission or derivation compute the retention class, allocated byte count and expiry from current policy in the same transaction. On each evidence, model and memory disclosure recheck the support expiry under the current retention clock. Use the earliest eligible validity deadline of a served view to invalidate caches. If a due closure cannot be filtered within the read budget, withdraw that affected view until maintenance commits the closure. Class, pin and expiry are immutable to sources. An enrolled policy with a null TTL retains that class until explicitly deleted or constrained by its category budget. An owner pin or revisioned policy changes the appropriate entries. Select due entries by the existing maintenance budget; persist the protected floor before withdrawing age-expired records, delete the eligible dependency closure, and keep exact rolling-retirement records outside the restorable journal. Metadata-only receipts are not proof that expired bytes remain.

Before forget, revoke, restore or other stale-head operations, clear or repoint the affected head in the same transaction that invalidates accepted state, then recompute from surviving authorized evidence. Clear the relevant cutoff with its pointer. Reopen current work as last-known until new evidence advances it. Memory selection is a typed artifact written only after acceptance or an applicable declaration/verification. Its input links include the actual grounds for significance. Feed identity is scoped to that exact selection revision; its opaque membership key is distinct from the stable semantic slot key. A selected memory bank can never become the system of record for the working head.

### Durable origin and memory membership

An allowed retained original or anchor stores independently readable content and its opaque origin identity in evidence_origin. The binding-scoped origin domain, positions and occurrence key refer to the upstream occurrence before lane-specific receipt numbering. Retained originals and measured anchors share that domain even if stream IDs and receipt sequences differ. Domain and occurrence keys are scoped opaque identities; no live-only body, raw mapping or receipt is persisted. Half-open UTC extents apply to time selectors; upstream positions are inclusive. An ordered-source occurrence selector identifies its opaque domain and exact position; a range represents a compact span of such occurrences. For unordered sources, use stable opaque occurrence keys and conservative time coverage. Never invent positions; use a source-assigned opaque single-occurrence domain with position zero if no ordered domain is available. This provenance edge is used for explicit forget even if the raw body expired. It is not a semantic dependency on the discarded bytes. Use exact input/support edges when a result actually requires those bytes. Before a full source deletion sweep anchors directly via binding. For a forget range include intersections even if raw receipts are retired. Persist origin_block for a confirmed occurrence/range/interval forget before opening the gate; admission and anchor creation reject future matching origin, including replays on other lanes or revisions. For unknown time/extent that cannot exclude intersection, block the affected binding representation until resolved or explicitly reauthorized. A partial intersection invalidates the entire anchor unless a new independent non-overlapping anchor is legitimately derived. Remove the anchor with its closure unless a new independently supported revision is derived through normal policy.

Reserve a strictly increasing feed seq before issuing an external mutation. Commit a contiguous served cut after each preceding entry has settled applied or has been safely withdrawn; only applied, currently eligible entries can disclose candidates. Publish one selected generation per scope, engine and partition. Clear selected in the same transaction that moves any selected generation out of ready. Incremental mode uses one rolling partition. Segmented mode can have several selected sealed partitions. Freeze generation plus served feed seq on a request. Historical reads also require original observation and admission eligibility, independent of the feed seq. Report published and pending counts separately.

Detach and clear payload pointers/operation IDs when forgetting a feed entry. Keep only opaque generation, reserved feed seq and a scoped HMAC selection key in the withdrawn membership while descendants or a restrictive cleanup can still consult it. External retirement changes service availability and clears remote references. It never cascades local membership or generation_use edges. Normal durable cognition uses attributable refs and exact local evidence, so it creates exact input edges. If a separately authorized opaque engine-derived item is ever persisted, bind it to a sealed generation plus the maximum feed position that could have influenced it, including in-flight inputs if applicable, before use. A forgotten member invalidates every opaque consumer at a cut containing that position even after remote bank deletion. No opaque durable dependencies are created from mutable banks. Reclaim retired metadata only when no consumer, held backup horizon or unfinished operation needs that membership for future erasure.

## Transaction rules beyond DDL

- `profile.config_rev` and `config_digest` select the active validated settings snapshot. Commit both in one update by expected old revision and digest. Check one row and commit the command receipt with it. The host stages and verifies immutable snapshots before CAS. Profile and store identity are fixed here. Bootstrap/restore selects the profile under the exclusive host lock. An ordinary settings command cannot change its database or guard locator. [Activation and crash orders](0720_configuration_and_entry_points.md#activating-a-settings-revision)
- File identity/permissions and source cursor secrets stay in the host. Binding rules are versioned JSON with precise deny/allow tuples over purpose, representation, locator and destination. Empty means deny. Update by expected policy revision and scope epoch; revoked bindings survive as disabled stubs to anchor receipts/tombstones. JSON shape limits and enum registries are application checks.
- Use a database-generated admission ordinal and an injected observation/admission clock. Seal artifacts, parts, supports and memberships after creating a revision; all updates to meaning create new artifacts. Store bounded original typed metadata as a canonical part. Store bytes per occurrence/part directly. This intentionally avoids reference-count and cross-scope deduplication code. Exact citations can still share one existing immutable artifact on replay of the *same* native occurrence.
- In a single IMMEDIATE transaction verify state, incarnation, epochs, lease, checkpoint and read ticket. First check the compacted retired prefix: a request wholly inside it returns retired_prefix (no content, no successful admission and no frontier change); a request crossing that prefix boundary is a conflict. Then check ACK: if range matches an ACK, require identical ordered digest and return current dispositions; a cleared ACK digest returns retired with no private lookup. Reject partial overlap or future seq. Insert/reuse artifacts by native key+revision under that scope only; compare full canonical digest. Reject conflicting native content, roll back whole batch. For a blocked native revision or a previously expired identical native revision encountered by automatic reconciliation, advance only with a retired receipt. The native key/revision marker is independent of transport position. Explicit owner reimport may clear an ordinary expired marker only after a current grant and deliberate import confirmation; it cannot clear a forgotten marker or origin restriction. Known-count gap may consume a seq range, unknown-count gap consumes one logical marker. Advance under `WHERE scope=? AND source=? AND id=? AND writer_generation=? AND next_seq=?`, checking the expected checkpoint under the same write lock. Assert one row or roll back every artifact, receipt, ACK and cursor write. Store ACK and high-water and return only after commit. Require contiguous ranges under write lock. Read-only, idle reconciliations that change a source bookmark emit an explicit coverage/checkpoint record.
- Store resource revision mapping as resource_member relations to original artifacts. Derived or inferred associations carry a basis artifact and lineage for invalidation. Materialize episodes as versioned derived artifacts with input edges to measured members. Owner declarations use unique subject/revision with expected previous revision checked in transaction. A correction's dependency on its target must also be an input if it contains copied evidence; for a removed target conservatively purge attached correction versions unless owner created an independent declaration.
- All job inserts use the **same Repo/connection** via Ecto.Multi. Discovery scans a bounded ord range and commits each work insert and scanned cursor together, including explicit skipped/ineligible disposition when needed. Scan only the registry’s source/derived kind allowlist and exclude internal manifests, attempts and chunks from scheduling. This prevents scanning the outputs of a stage back into the same stage. Scanned is discovery progress, not projection completion. Advance engine cut only across fully accounted eligible inputs. Queries with cut constrain recorded ord as well as occurred time. A source record recorded late can contribute to a current view but never silently alter a frozen historical answer.
- Before external work, insert attempt and freeze a manifest artifact with input edges. Include parser/model/config/prompt version and actual input extents, plus generation_use for opaque engine context. Before accepting, reread the fence, ensure input closure still exists, validate all supports, insert output + input edges/supports and CAS work from queued to accepted in the same transaction. Assert exactly one updated row; otherwise roll back all output rows. Constraints enforce scope/order and direct support membership. Service verifies input origin, claim selector, UTF-8 boundaries, nonce and manifest equality. If citation requires transitive source, include that original as a direct input of the output.
- Exact timeline uses `scope + occurred_us + id` keyset descending, frozen maximum ord and authorized time filters. Undated originals appear in an explicit “time unknown” stream ordered by ord. FTS uses authorized prepared MATCH expressions built from bounded literal tokens, inner joins to current same-scope artifact/part and a bounded candidate limit. Maintain FTS only for eligible text, explicitly delete it in the purge transaction. Never serve raw FTS snippets before the joins and scope check.
- Operation payload is a versioned closed command, encrypted/host-protected where required; any evidence-bearing data must be a referenced artifact with tracked dependencies. Store only opaque targets and controlled outcomes in operation rows, scrub params/result_ref when retired. Dispatched effects and restrictive maintenance have independent state machines. Every mutation checks owner_key + ID + digest and expected revision; retry returns existing status. Manage external backups separately from SQLite.

### Serializing retained lease handoff

ProfileGate owns the live PID, monitor ref, ticket and expiry. The stream row holds a monotonic writer generation as a fence. Initial value zero has no holder. On retained open, Gate validates the delegated local caller and profile/scope policy, fences any prior handle locally, and advances this counter under an IMMEDIATE writer transaction. Read the committed cursor there. Issue the new lease and credits only after commit and a final live gate check. A failed or uncertain open leaves the stream closed locally. On retry allocate a fresh generation and read the durable cursor. Gate never reconstitutes a lease merely from the counter.

A retained admission authenticates the live calling process before handing bounded work to the Repo. Carry the validated generation and immutable ticket bounds into the transaction. Under the write lock compare store ID, profile/scope fences, binding policy, writer generation and monotonic ticket deadline before taking even the duplicate-ACK branch. A worker never renews its own authority. Successful close/replacement serializes on the same row. For close, including matching owner DOWN, first close the local handle, then advance only the generation still owned by that lease. A late DOWN for A cannot close B. Retry a failed durable close while locally closed. Refuse new issuance until the DB fence is reconciled. A gate restart's disarmed epoch fences all earlier writers. No PID, token or live-only cursor enters this table.

There are two valid write orders. If A commits first, B opens at A's resulting frontier even if A never receives the reply. Withhold private ACK contents if A has already lost authority. If B's generation commits first, A fails the fence, including on an exact ACK retry. No A rows or cursor changes can commit afterward. The same ordering applies to a restrictive epoch write. If the previous bytes are unavailable, a successor can resume at the actual committed cursor. Use a gap for an unrecoverable, uncommitted extent. Native stop and local denial take effect without waiting for SQLite. A transaction already ordered before the durable fence can be present after recovery. Confirm persistent stop only after the fence and required guard transition are durable. Distinguish this last admitted range from the time the native producer stopped.

### Receipt reconstruction and purge

The unique artifact and tombstone keys `(scope,source,native_key,native_rev)` identify one representation of one upstream revision. Use the representation-bound revision HMAC and canonical origin tuples in [0710](0710_contract_catalogue.md). Query by canonical origin for occurrence/range forgetting across representations. For example, expiry of a retained text original marks only its text key. An occurrence forget checks surviving origin rows and inserts an origin block even if every matching representation has already expired. New sequence positions with an already-admitted representation of that revision reference its existing artifact. A receipt records durable acceptance. Insert a duplicate_position row in the same transaction only for a newly accepted position that reused an existing native revision. Fresh inserts have no marker. Delete these markers on retirement. In an ACK replay read these rows under the current grant. Return the end of this batch and the **current** stream frontier separately. Match the batch digest first, even if later batches advanced the frontier. A forgotten or expired position has only its range and retired status. Clearing an intersecting batch digest makes the whole previously acknowledged range a retired ACK on exact-range retry. A different range overlapping an uncompacted acknowledged batch is a conflict. Never reinsert or expose contents from that range. A compacted retired prefix has the distinct retired_prefix disposition and no exact replay proof; it is not a new ACK.

A new attempt created after a restrictive pause can resume an eligible incomplete logical task under the new fence. On discovery/reconciliation inspect the work row even if the scan cursor has passed the input. CAS an invalidated row back to queued only after rechecking the full current policy, matching store and existence of all inputs. Replace fence and job ID atomically and increment the delivery attempt by creating a fresh attempt ID. At start of each delivery insert its attempt and upsert active_attempt in one fenced transaction. Validate the current Oban job and delivery number before replacing the pointer. Use a fixed-width ID derived from the work ID, job ID and Oban attempt number, so a duplicate start is idempotent. Accept only when this exact attempt is still active and the job, inputs and fence match. Delete the pointer on terminal settlement. A late superseded worker can only record its own abandoned outcome. Revoked, forgotten or superseded inputs stay terminal. On restore remap or discard every job belonging to the previous store incarnation before starting Oban.

Store only controlled failure codes in Oban errors and job metadata. Catch and classify parser, HTTP and SQL errors at the boundary before returning a retryable code. Sanitize task exits, telemetry and process crash reporting. Qualify forced tool and driver crashes using unique synthetic sentinel text.

## Index, retention and semantic eligibility invariants

The current-task composite foreign key is deferred to permit atomic insertion of the task revision and its index in either order. Commit must reject a missing or cross-task revision. Before deleting a revision, repoint or clear current_task and its focus/question/prerequisite/claim indexes as appropriate; do not leave dangling pointers. Validate parent and prerequisite cycles in the same transaction. Immutable task histories retain inferred and owner origin; eligible task/resume queries include both.

Retention policies have a stable scope/class identity; keep the row while any entries reference it. Each entry stores the policy revision used and the effective deadline and byte allocation. Preserve policy changes as immutable owner-operation artifacts; ordinary changes apply prospectively unless the owner explicitly selects retroactive behavior. Pinning cannot override a restriction. Owner unpinning and other persistent retention restrictions use the independent pending/stable guard before the new policy is effective or acknowledged, including when there is no immediate deletion. Prospective settings do not retroactively change deadlines but a more permissive backed-up setting cannot replace the current restrictive policy. A rolling class may select oldest unpinned eligible raw entries under a preapproved cap rule; write/read back a protected record of their exact opaque artifact IDs before withdrawing them, then settle expiration closure and visible coverage before admitting over-budget data. A staged restore consults that independent record even if the original TTL has not elapsed. Durable knowledge and selected/pinned evidence are not rolling by default. For each release of private bytes, context, or model inputs, consult the independently protected expiration floor before eligibility. Persist any deadline-crossing floor before excluding an item as expired, serving a post-expiration view, or acknowledging expiry. Fail closed for affected views if the floor cannot be established. A restart or rollback may not revive logically expired evidence.

Selection_state indexes immutable memory-selection revisions and their accepted correction/retraction decisions. Preserve decision history as immutable scoped artifacts (each index row references its current decision artifact; decision_ord must equal its journal ordinal) and use admission ordinals to replay it; state is a rebuildable current eligibility index, not a substitute for evidence lineage. The selection key identifies a semantic subject and claim slot, rather than the changing value. A new supported value atomically supersedes the former current revision; retraction withdraws it from current recall. Each feed refers to its exact immutable selection artifact. Current recall checks selection eligibility at the frozen request cut and current restrictive/expiry fences; historical views use the applicable prior belief with its classification. If backend-derived passages disclose or depend on ineligible documents, reject the entire passage. Restrictive deletion clears state and affected feed refs and invalidates opaque consumers, but ordinary supersession preserves eligible historical originals. Purge and rebuild indexes in dependency order; no remote state grants local eligibility. A generation cutoff freezes eligible local evidence, not a snapshot of remote ranking.

## Retirement and safe metadata reclamation

Before ordinary source-original expiry or authorized rolling eviction, persist an `expired` native key/revision marker in the same fenced purge transaction. Use a `forgotten` marker for restrictive deletion; never downgrade it on conflict. Upsert by exact native identity, never delete-and-reinsert a restriction to change its disposition. Only proven safe restriction reclamation may remove a forgotten marker. The admission planner consults origin blocks and these markers before artifact reuse or insertion. A genuinely changed upstream revision may be eligible under current policy; mere cursor movement or a repeat scan is not a new revision. For a deliberate import do not claim exact equivalence to expired bytes when their digest is no longer retained. Preserve the upstream revision and the newly observed representation/fidelity. Unknown or unstable upstream identity cannot certify replay-safe historical reconciliation. An explicitly authorized deliberate reimport identifies the expired occurrence/revision or bounded uncertain restore selection, checks current scope and origin restrictions, and binds an owner-confirmed import operation to the exact actual page. Clear only ordinary expired markers in the same transaction as new eligible admissions; an existing eligible original is reused without renewal. Unknown old-history identities may be admitted only under the approved restore-uncertain selection. Record the owner import decision separately. Never change the original observation time or pretend it was continuously retained. If markers were missing from a restored database, automatic overlap/reconciliation of potentially previously admitted old records remains paused until a verified forward-only boundary or deliberate owner reimport is established; report the uncovered interval rather than manufacture a new retention lifetime.

Measure payload and consistency-metadata bytes separately. Set a finite per-profile metadata budget and warning threshold at enrollment/configuration; account for SQLite pages and WAL, receipts and ACKs, origin restrictions, task/interpretation history, work and attempts, generation membership, lineage and indexes. Aggregate diagnostics contain no content. Reclaim only after proving the corresponding correctness obligation has ended. Under the exclusive writer transaction compact a contiguous prefix of wholly retired receipts through a full batch boundary when there is no live replay lease, no still-needed gap/coverage evidence and the source contract accepts retired-prefix responses. Advance stream.retired_through and remove eligible gap rows, duplicate markers, receipts and covered batch ACK rows together in foreign-key order; never advance next_seq, lose the ability to reject overlaps, or compact an accepted position whose evidence remains available. If needed keep an authorized coarse coverage summary, not source bytes. Closed stream identity cannot be reused. Keep stable origin/expiry/forget markers while reconciliation could encounter them; merge ordered ranges only when exactly equivalent and never use a probabilistic filter as an authoritative denial. Reclaim only with verified permanent upstream retirement, a destroyed retired binding identity with no reenrollment path to its restricted data, or an equivalent preserved restriction. Preserve minimal work-settlement keys until replay/discovery can no longer reissue them, and remove obsolete attempts/manifests only when no live operation, evidence or replay depends on them. Keep generation membership while any eligible local consumer or compatible managed backup requires it. Keep task revisions and lineage while eligible historical facts, evidence or dependents require them; an aggregate cannot silently substitute for a citation. Clear dependent index references before removal and run foreign-key and journal/FTS reconciliation. The same rules govern interpretation-unit metadata; pending work cannot be compacted as interpreted.

When no safe reclamation is available, pause affected durable admission or background publication at its budget and expose the exact reason/coverage; do not delete required identity, restrictions or lineage. Report actual physical file/WAL occupancy separately from logical bytes reclaimed. Checkpoint or compact the file only through supported SQLite maintenance while writers are gated and sufficient temporary disk is available. Never promise that deleting rows immediately shrinks the file.
