# Changing the stack

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


Before work, on resumption and before each substantial change, refresh the [user journey](initial-build.md), [execution authority](execution-authority.md), [contract ownership](contract-ownership.md), [configuration](full-system.md) and [acceptance gates](20261219/acceptance.md). Check actual source, dependency graph, artifacts and pending changes. Keep this reference current as the product evolves.

## Active scope

Follow `AGENTS.md` and the root `mix.exs` (`blitz_workspace`) in each repository. Its explicit `projects` list defines routine Mix QC; adjacent comments identify active qualification-only fixtures. Keep other child projects out of active dependencies, shared tests, CI, formatting and analysis. They may run their own tests. Promote a project only after reviewing its implemented integration. Use ordinary checkout builds and the owning native/SDK and prepared-consumer gates; do not turn the broader design matrix into routine tests for future features.

Keep cleanup within selected projects. Check for unused lock entries after a dependency change and verify the filtered dependency graph for each affected environment. Resolve code paths from the current application list. Stale build directories can contain modules from retired applications. Do not scan every child project or edit unfinished projects to satisfy an active check.

## Follow one call through the system

1. Bridge observes trusted inputs and generates reviewed semantic operations. Prepare the deployment once. Confirm that the runtime closure excludes build tools.
2. Check the pinned context and the exact operation admitted by Pit. The endpoint owns admission, settlement, deadlines and resource publication. Follow concurrent calls through contention and owner loss. Check the bound on each queue and byte buffer.
3. Follow one request and terminal through the neutral SDKs to the typed Bridge handler. Preserve identity, scope, raw bytes and result validity. Check where each conversion happens.
4. Trace stop and loss to the custody provider. Delivery, execution, publication and physical cleanup need distinct evidence. Account for unresolved work before allowing reuse. Compare every affected configuration, including Full with pooling disabled.

For the generated client, refresh [the deployment map](initial-build.md#choose-custody). Check Worker.Guest and its State reducer, the selected linked or Independent adapter and both guest SDKs together. Verify the distinct attached Endpoint only when that path changes. Validate the exact target containment and follow independent recovery through the original native record. Keep the evidence for linked, local Independent and agent execution distinct.

## Change the responsible layer

Identify the user outcome, invariant, owner and smallest direct solution. Check the consequences for other configurations, including failure, recovery, deployment cost and retained resources. Simplify while preserving functionality and guarantees. Fix custody defects at the custody provider by replacing or removing faulty behavior. Never add compensating logic to another layer. Remove dead paths, obsolete examples, redundant tests and superseded guidance in the same change. Resolve material design conflicts before revising the contract.

Use the smallest set of public consumer scenarios that proves the required behavior. Reuse neutral contract histories, shared wire vectors and real language integration scenarios. A code edit alone does not justify another test. Complete coherent changes across the stack before consolidated builds, qualification and measurement. Rerun affected gates together after repairs. Keep guides aligned with observed behavior, supported configurations and remaining limits.
