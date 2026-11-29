# Snakepit / SnakeBridge — skeleton remediation plan

**Current execution baseline:** `snakepit-remediated.zip` and `snakebridge-remediated.zip`. **Normative input:** [D-01–D-15](../decisions.md), [C01–C12](../requirements.md), [configuration](../configuration.md) and [evolution contracts](../evolution-contracts.md). The original remediation plan is integrated here with its IDs, work scope and acceptance criteria intact. The prior source-remediation pass addressed parts of R01–R14; no qualification gates are closed. Use the [updated R00–R16 status ledger](../implementation-status.md#3-work-package-disposition-next-execution-baseline) before implementing a package. Baseline probe evidence predates the delivered source. This plan does not supersede the architecture or the retained feature backlog.

## Start here

Do not rebuild the skeletons again. Work from the uploaded trees, preserve the ten-project graph, and correct the existing seams. The unit of work is a small, testable change spanning the actual affected owners, not completion of one whole component in isolation. Do not ship new features on unqualified contract foundations. Baseline failures and missing native tools are explicit blockers, not instructions to bypass validation.

| Gate / work packages | Immediate result | Depends on | Exit evidence |
|---|---|---|---|
| G0 / R00–R02 | Trustworthy baseline, remove Observer duplication, inventory config and state | None | Native tooling available; isolated tests, unique source/task/assets, source hashes |
| G1 / R03–R05 | Consistent config, request/settlement/capability/wire contracts | G0 baseline; Observer cleanup can proceed independently | Resolver tests, shared positive/negative vectors, explicit compatibility matrix, pure contracts |
| G2 / R06–R08 | Python semantic fixes, monotonic cleanup, guest incarnation lifecycle | G1 semantic/wire definitions | Four reproduced defects reversed into passing regressions; live channel lifecycle tests |
| G3 / R09–R11 | Endpoint/Pool handoff and recovery, peer proof, durable custody | G1, G2 for guest/session portions | Deterministic OTP fault tests; isolated real Systemd proof and record crash/upgrade tests |
| G4 / R12–R14 | Stable binding generation, Env approval, independent artifacts | G0 Observer, G1 wire, G2 semantics; live qualification after G3 | Native generation tests, actual artifact build/projection/install, matching compatibility tests |
| G5 / R15–R16 | End-to-end qualification, graceful operations and scaled Python differential testing | All relevant earlier gates | Native↔Python differential, deployment and release matrix; explicit scope of supported profiles |

Gates are dependencies, not a staffing waterfall. Work on config inventory, source cleanup, pure vectors and deterministic fixture design can proceed concurrently. Do not merge a changed wire representation or generated ABI as an uncoordinated one-sided patch. Maintain one compatible integration branch while both sides change.

## Documents

| File | Scope |
|---|---|
| [01-baseline-configuration-contracts.md](01-baseline-configuration-contracts.md) | R00–R05: precise starting tasks and pure contract foundations |
| [02-guest-runtime-custody.md](02-guest-runtime-custody.md) | R06–R11: semantic fixes, guest recovery, OTP handoff and custody |
| [03-generation-deployment-qualification.md](03-generation-deployment-qualification.md) | R12–R16: artifact/Env stability, deployment and real-library conformance |
| [04-acceptance-matrix.md](04-acceptance-matrix.md) | Test IDs, stimuli, expected assertions, execution surfaces |
| [05-traceability-and-exit.md](05-traceability-and-exit.md) | Every audit finding, all C requirements, PR review and exit criteria |

## Non-negotiable implementation rules

- Endpoint owns physical admission and physical attempt settlement; Pool owns only its jobs/selection/reservations. Guest owns Python objects and cleanup; Lifecycle/provider owns physical custody. No extra authority process, scope process, shared ledger or scheduler.
- Use centralized configuration conventions per product, no fake switches. Provide both safe alternatives if simple; if costly, preserve real identities and authority boundaries instead of placeholder implementations or generic frameworks.
- Recovery default replacement after unresolved uncertainty; clean handoff/recovery only with positive proof. Publication default retire affected session; never automatically replay unknown work. Arbitrary finalizers no implicit replay; explicit retry-safe cleanup only. Peer-to-launch proof mandatory. Compatible upgrades preserve custody; future migration on actual need.
- Python fidelity is required in supported domains. Unsupported is explicit, not silently lossy. Verify against native Python, not just serialization equality.
- Keep all historical evidence and record actual results. Native OTP, real Systemd, Weld and detached package tests remain unqualified. Do not call the initial profile production ready until applicable gates are run and passed.

## Evidence and execution baseline

The earlier independent audit reported 42 passing Python tests and wrapper exit 2 at missing native tools; it reproduced four defects on an older baseline. Host races and provider seams were static traces. Historical [probe output](../evidence/current-audit/probe-results.txt), [test log](../evidence/current-audit/baseline-python-tests.txt), [probe script](../evidence/current-audit/reproduce.py) and [input hashes](../evidence/current-audit/input-sha256.txt) are retained unchanged. The probes assert baseline defects, not acceptance. The later remediated repositories contain source changes; no test result is carried forward as evidence for them. [Current inventory](../evidence/current-source-inventory.json), [static checks](../evidence/remediated-static-checks.json) and [validation](../validation.md) identify the actual current evidence.
