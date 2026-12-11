# 0870 · One occurrence, two representations, one forget selector

The fresh profile uses the recipe in [0710](0710_contract_catalogue.md#envelope-and-canonical-digest) and the full editor fixture in [0690](0690_qualification_and_review.md#minimal-admission-transcript). This replaces the earlier Windows draft of the item/2 preimage before any product writer ships. The checked-in archive-v3 store retains its own format.

| Identity | Stable through | Changes when |
|---|---|---|
| Native key | Multiple authorized representations of the same occurrence, reconnect, grant or stream changes | Scope, source namespace or upstream occurrence changes |
| Native revision | Replaying the same representation and upstream revision | Occurrence, upstream revision or representation changes |
| Canonical origin | Independent retained siblings and their separately authorized anchors | Actual upstream occurrence or covered span changes |
| Receipt | Exact authorized retry of a committed range | A new position or stream has its own receipt, even when it refers to the same artifact |

Seal segment membership before deriving a replayable item. Preserve disjoint origin extents. The source binding for each six-field tuple is the source in the enclosing item. Sort by canonical tuple bytes and reject repeated journal keys within an item. Check the original grant at every replay. A relocation or re-enrollment that cannot establish the prior upstream identity leaves the historical interval unavailable.

For the worked example, acquire the text and independently measured representation of editor save 41 under separate grants. Hash the permitted original bytes once per representation. Changing only the last origin position from 41 to 42 changes both item and batch digests. A model reading that same original contributes no additional occurrence. The stored representation can expire while its independently permitted sibling remains inspectable. A Jarvis-derived measurement which actually uses the text carries that dependency and expires with it.

## Admission and erasure oracle

Run the following branches from the indicated state. Use the public admission result, current frontier and durable rows as the oracle.

| Starting state and operation | Required result after commit or rejection |
|---|---|
| Genesis. Admit vector at seq 1, then lose the ACK. Renew authorization and retry the identical batch, including both checkpoint digests. | One artifact and original receipt. Exact retry returns its recorded disposition, batch end 1 and current next sequence 2. The original previous-checkpoint digest predates the current checkpoint. Match an existing exact ACK before applying the new-batch checkpoint CAS. |
| Same state, redo seq 1 with changed last_pos, or deliver that changed item at seq 2 under the same representation/revision. | Conflict. Neither path alters origin, receipt, checkpoint, FTS nor pending work. On seq 1 the batch digest differs. On seq 2 the native identity matches but item digest differs. |
| After seq 1, deliver the identical item at a fresh position with a valid checkpoint transition. | One additional receipt and duplicate-position marker reference the same artifact. A fresh position adds zero original events or independent support. |
| Admit an authorized count representation of occurrence 41 under its own key. Then preview occurrence forget for binding S, domain d4, position 41. | Two artifacts may coexist and have different retention deadlines. The preview includes both and all dependent closure. Unrelated position 42 survives. Confirm installs the origin block and withdraws dependent claims/search entries. Replaying either representation is retired. |
| Instead ordinarily expire only the value representation at its deadline. | Its exact retry returns the specified retired disposition after digest scrubbing. A separately eligible count can survive. The expired value cannot reappear through overlap, and a surviving count cannot supply the missing text. |
| Compact a wholly retired prefix and retry that prefix. Also try a batch that straddles its boundary. | First request gets `retired_prefix` without an ACK or extra credit. The straddling batch conflicts. Reopen uses the existing committed frontier. |

The transaction must validate the current grant even on exact ACK replay. Apply the independent guard and read-time expiration checks before exposing any artifact reference or retained content. [Receipt reconstruction](0650_sqlite_schema_and_transactions.md) · [Restrictive change and restore](0670_profile_creation_and_recovery.md)
