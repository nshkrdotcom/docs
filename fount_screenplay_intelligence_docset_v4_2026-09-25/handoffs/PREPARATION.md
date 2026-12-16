# Initial docset preparation — 2026-09-28

Historical creation record for the superseded four-phase layout. The active six-phase plan and current next action are in `state.json` and `NEXT_HANDOFF.md`; see [six-phase refactor](SIX_PHASE_REFACTOR.md). The original inspection and tooling results below describe their original checkpoint.

## Runtime destinations

- fount: `../fount`
- docset: `../brainstorms/nshkrdotcom/docs/20260928/fount`
- docset_canonical: `../brainstorms/nshkrdotcom/docs/20260928/fount`
- docset_git_root: `../brainstorms`
- system_one_sdk: `../system_one_sdk`
- inference: `../inference`
- agent_session_manager: `../agent_session_manager`

This is a new four-phase implementation plan. No phase is implemented or runtime-certified by this documentation task. The plan uses four substantive implementation phases and the older docset's repeating web-chat/source-overlay/runtime-QC workflow.

The current source anchors were inspected locally and are recorded in SOURCES.md. The operational docs alias was verified to resolve to the canonical path above. The original proposal remains at the 20260927 sibling directory. This docset is self-contained and contains no inherited mutable Phase 16 banner.

Initial next action: prepare fresh five-XML inputs from committed source and this docset, then give them to web chat with NEXT_HANDOFF.md. Web chat selects Phase 01 automatically. The next local agent at NOT_STARTED prepares inputs; after source delivery at OFFLINE_IMPLEMENTED it performs QC. Do not treat this preparation note as implementation evidence.

Docset verification: six Python behavior checks pass for phase routing, evidence gating, ordering, integrity, links and full reproducible ZIP transport. These are tooling checks only; all Fount implementation phases remain NOT_STARTED.