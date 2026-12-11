# Evidence, continuous cognition and memory

## From an observation to durable knowledge

```text
 Time
   |
   v     Nook -> Jarvis: eligible retained page
         Jarvis -> SQLite: evidence + receipt + wanted cut
         SQLite -> Jarvis: commit
         Jarvis -> Nook: durable acknowledgement

         Jarvis -> SQLite: seal primary unit + freeze eligible context and prior claims
         SQLite -> Jarvis: exact evidence and cutoff
         Jarvis <-> Hindsight: optional attributable historical candidates
         Jarvis -> local model: interpret authorized packet
         Local model -> Jarvis: proposal + support refs
         Jarvis -> SQLite: validate fence, commit revision + unit disposition

         If significant independently supported knowledge:
           Jarvis -> SQLite: commit selection + lineage
           Jarvis -> Hindsight: append eligible new document
           Hindsight -> Jarvis: operation/document confirmation
           Jarvis -> SQLite: advance verified served cut
```

Commit and served-cut operations belong to SQLite; no external call occurs inside the write transaction. A measured view can advance before inference finishes. Capture acknowledgement proves journal acceptance, not interpretation. Semantic publication is separate from accepted working state. Qualified append preserves earlier eligible recall; segmented fallback publishes bounded new segments and reports reduced coverage if cross-segment consolidation is unavailable.

```text
 Raw eligible evidence     Independently approved retained anchor
       |                                     |
       v                                     v
 Live or saved context                  Retained-only packet
       |                                     |
       v                                     v
 Local interpretation                  Local interpretation
       |                                     |
       v                                     v
 Ephemeral live overlay                Accepted durable claim
                                             |
                                             v
                                        Hindsight selection
```

A saved claim may survive ordinary raw expiry only when an independently accepted actual-input closure supports it. A mixed-lifetime interpretation requires fresh retained-only rederivation before enduring selection. Merely creating an anchor or copying an old model response is insufficient. Explicit forget matches canonical upstream origin across representations and reaches the anchor and its dependents. Corrections supersede current semantic slots without automatically erasing eligible historical beliefs. The served cut freezes evidence eligibility, not remote ranking.

```text
 Unit 1: processed    Unit 2: pending    Unit 3: processed
       |                    |                  |
       v                    |                  v
  Accepted result           |           newest accepted head
                            |
                            v
                    bounded historical call
                            |
                            v
                  settle exact primary coverage
                  (head does not move backward)
```

The newest head can be fresh while coverage is partial. Record omitted primary members and acquisition gaps separately from model uncertainty. An unavailable interval is not interpreted merely because a newer result exists.
