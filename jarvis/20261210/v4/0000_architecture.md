# Jarvis and Menu Nook architecture

Jarvis continuously observes authorized work on the Windows desktop, interprets changes with local inference, and maintains a working view of what the owner is doing. It can follow interactions across ordinary Windows applications before the owner asks a question. Application integrations supply finer evidence where they exist. The owner can inspect what changed, how Jarvis reached its interpretation and where coverage is incomplete.

Opening the paired product on the unlocked desktop starts the built-in desktop source with full keyboard and pointer reporting and local saving. No app, window, event, or storage selections are required. [Desktop recording defaults](0920_desktop_recording_defaults.md) governs the shipped desktop behavior. The [docset index](README.md) identifies the controlling contract for each boundary and the [first owner story](0500_delivery_and_qualification.md#one-owner-story-through-the-release) connects live interpretation to later recall.

## Fundamentals for every feature

| Question | Decision shared by adapters, storage, cognition and UI |
|---|---|
| Who can obtain or use this information? | Nook authenticates the owner, resolves the physical object and can stop acquisition locally. Jarvis checks subject, scope, representation, purpose, destination and current fence. Recheck on admission, model issue and final disclosure. Enrollment permits configuration. A grant names an actual use. |
| What happened once? | Bind a source occurrence to its original revision and upstream origin. Several permitted representations, delivery attempts, model passes or citations may describe that occurrence. Give each retained representation an independent ID and lifetime. Show a gap when identity or coverage cannot be established. |
| What is known? | Keep observed source values, deterministic measurements, model inferences, owner declarations and independently verified outcomes distinguishable in the owner's view. A window image establishes the captured pixels. A model's account of that image carries its own fallible interpretation and the same underlying evidence. |
| When was it known? | Effective time locates an event in the owner's work. Admission order determines what was available at a given recording cut. Current authority and expiry still govern disclosure of a historical view. A late observation can explain last Tuesday while remaining absent from the account Jarvis could give on Tuesday. |
| What can survive failure? | The BEAM process holding a lease, live context or owner session can disappear. A SQLite commit fixes the retained cursor and result. A new owner resumes that cursor with a fresh fence. An external call may still be running after its worker exits. Reconcile its outcome before releasing capacity or issuing another effect. |
| What justifies long-term memory? | Preserve the complete actual-input lineage separately from the subset cited to the owner. Durable learning requires independent, authorized support of the necessary lifetime. A forget follows origin and dependency edges across representations and projections. |
| What makes the system useful? | A current or historical account names the relevant work, opens the supporting revision, distinguishes an unresolved question from an outcome and respects corrections. Measure accepted coverage and freshness with failed and pending work visible. The owner decides whether the account enabled resumption. |

## Runtime in one view

```text
Win32 interactions + desktop UI / frames + application evidence
                              |
                              v
                    Menu Nook Desktop host
                              |
                     authorized observations
                              |
                              v
                    Jarvis evidence / context <----- eligible historical refs
                       |              |                         ^
                       v              v                         |
                    SQLite       Local interpretation           |
                    evidence           |                        |
                       ^               +<--> Inference/Ollixir  |
                       |               |                        |
                       +-------- accepted working state        |
                                       |                        |
                                       v                        |
                              eligible memory selection         |
                                       |                        |
                                       v                        |
                                   Hindsight ------------------+
                                       |
                                       v
                                   PostgreSQL
```

**Legend.** The first two lines are acquisition. The arrows after admission carry bounded local context, accepted interpretations or historical candidates. Jarvis writes retained evidence before deriving claims from it. Inference/Ollixir supplies local execution for ongoing cognition and owner requests. Hindsight sits on a separate memory path and returns candidates through Jarvis’s evidence and authority checks.

- **Nook observes.** Reuse the native input and foreground event producer. The Jarvis source receives authorized event-level activity, including full eligible hardware key and pointer reports under the built-in personal desktop policy, plus window, accessibility and visual context. Accessibility and visual observations supply meaning when an app lacks an adapter. Private contexts and sensitive input are handled at acquisition. Observation, model disclosure and retention have distinct grants.
- **Jarvis understands.** Pure functions build context from ordered evidence and independently supported task claims. The default personal-work scope joins approved sources across apps. Oban delivers eligible background interpretation even with an empty question queue. Inference/Ollixir runs local activity, task and working-state requests. A validated result updates the current-work view in SQLite. Deterministic evidence and coverage still advance during a model outage.
- **Jarvis remembers.** A local policy selects significant, attributable interpretations and verified or declared outcomes for durable semantic memory. Hindsight extracts, consolidates and recalls across that material in its own PostgreSQL. Routine projection sends only new selections. Retained evidence anchors support durable learning after raw input expires. Its availability has no bearing on evidence capture, local interpretation or working-state updates.
- **Jarvis assists.** The current-work view updates on its own. Questions combine current context, exact SQLite/FTS5 evidence and validated historical candidates. An answer can use the same local model boundary as continuous cognition. An external action still requires its own approval.

## Product guarantees

Continuous understanding means the measured view advances independently of model execution; eligible background interpretation advances without an owner prompt, and neither path requires Hindsight. The owner sees measured facts, inferred hypotheses, current focus, parallel work, freshness and incomplete coverage separately. No unavailable modality is silently replaced by an assertion of intent. The latest interpreted head is a freshness indicator, not a claim of contiguous coverage. Report processed, partial, pending and unavailable activity separately; meaningful closed intervals remain eligible for historical interpretation even when a newer foreground context takes priority. Interpret owner-authorized desktop contexts only; do not capture protected input, credentials, private contexts or other people's activity without their authorization. The desktop owner can pause immediately and inspect or revoke every source grant. Application adapters enrich rather than replace desktop understanding.

Long-term learning includes discoveries, negative results, decisions and rationale, recurring procedures, preferences, verified outcomes and interrupted tasks. Durable learning requires independently authorized inspectable semantic evidence and an independently supported accepted claim whose actual-input closure has the intended lifetime. Creating an anchor beside a short-lived interpretation does not extend that interpretation’s lifetime. An explicitly approved durable anchor or selected original is retained until owner deletion, revocation or a chosen expiration policy; finite evidence history and enduring authorized knowledge are distinct. Never retain a live-only inference indirectly. Report the difference between what was understood live and what can be recalled later. Historical suggestions are passive, cited and optional. Distinguish what happened by an effective time from what Jarvis knew at a recording cutoff. Ordinary expiration retires local evidence without silently renewing its lifetime through automatic reconciliation; restrictive owner retention changes cannot be undone by restoring a managed backup. Current knowledge excludes superseded claims; historical views can show former beliefs with their correction chronology.

## What is established

The source review establishes that Menu Nook already produces native input and window events. The prior dependency runs establish a viable Elixir/SQLite/Oban build. The direct local model check failed the ambiguous-interaction case. The Windows desktop slice, selected vision quality, pinned Hindsight lifecycle and reference-load freshness still require focused product acceptance.

## Implementation and scope

The paired desktop product runs Jarvis inside the Menu Nook Desktop BEAM. Preserve the two repositories, Jarvis’s Blitz workspace and `menu-nook/examples/desktop/mix.exs`. Nook owns Windows I/O. Jarvis owns context, inference orchestration, accepted working state, evidence and memory selection. Ecto, SQLite/FTS5 and Oban Lite handle storage, search and durable jobs. Inference and Ollixir provide the local model adapter. Hindsight owns semantic memory. Ash and Jido are excluded. Broader sources and approved actions remain in the work plan. The base desktop observation capability includes UI and visual context with their own coverage indicators.

The paired release starts from a fresh, disarmed profile. Builds, tests, install and normal use require zero user-set environment variables. Use fast deterministic async ExUnit feature tests. A justified slow or live case is explicitly selected. Implement the diagnostic event with its feature.
