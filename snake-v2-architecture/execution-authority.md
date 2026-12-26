# Where a generated call becomes executable

> **Status:** normative design and extension contracts, reconciled against the [current source baseline](current-state.md). Current implementation and reported development evidence are distinguished there; unqualified capabilities are requirements, not availability claims.


**[D-43–49 · Foundation freeze](foundation-freeze.md)** · Dedicated local Sub Direct copied calls rely on installed catalog approval. The per-request Evidence and Grant flow below applies to dynamic authorization. Concurrent sessions use independent exchange and lane limits.


[First Direct build](initial-build.md) · [Full system](full-system.md) · [D-35–39](contract-ownership.md) · [Contract gates](20261219/acceptance.md)

## Placement and completion

The host chooses a context and executor. The generated function supplies an operation and interface reference plus bounded input. An isolation requirement constrains the host’s choice. In current Core, `Requirements` accepts unspecified or external isolation. Advisory suitability alone cannot enforce isolation. The evidence-based `Admission.check/5` path compares actual placement to the supplied constraint. The dedicated linked session has its own admission path.

An embedded executor is a future profile. Before enabling one, demonstrate that an external-only request cannot reach native code, including after a stale eligibility decision. If a caller dies or times out after dispatch, keep capacity charged until actual native completion or proven retirement. Caller death alone cannot establish that a NIF or interpreter stopped. Sub retains authority over separate OS processes only.

## Dispatch authority

A client asks for an operation. The selected authority knows which approved code will execute it. That authority validates the input, constructs the dispatch, authorizes the actual work and assesses the reply before reuse. The [current consumer](initial-build.md) exercises those decisions at the controller. Delegating execution authority remains a separate step.

```mermaid
flowchart TD
  G["Generated Elixir call"] --> I["Bounded Invocation with ref and input"]
  I --> L["Direct pinned executor"]
  I --> P["Full optional pool or placement"]
  P --> A["Executing authority"]
  L --> A
  C["Installed immutable definitions"] --> A
  A --> D["Select binding and construct dispatch"]
  S["Attested principal and live owner"] --> H["Local approval or host policy"]
  D --> H
  H --> V["Verify installed approval or exact grant and current evidence"]
  V --> B["Concrete Operation to binding"]
  B --> X["Guest verifies native export"]
  X --> R["Correlate receipt and assess with selected definition"]
  R --> O["Owner decides publication, cleanup and reuse"]
```

## D-40 · Select before native lowering

A generated call supplies `Core.Invocation{ref, input}` inside `Request.operation`. The ref is the exact operation/interface pair. Validate with `Request.ingress/1` before queueing or forwarding. Input must already fit `Core.Value` depth, count and byte budgets. Check scope and handles again after lowering. A pre-lowered referenced `Operation` at ingress is an error.

| Contract | Interface input | Authority output |
|---|---|---|
| Direct Python | Positional list, ordered keyword pairs and result policy. Missing arguments remain absent and explicit nil is present. | Approved ABI, module, kind, path, validated argument containers and policy |
| Direct Rust | Bounded positional list | ABI, typed argument checks and static operation route |
| Reviewed shared text example | One UTF-8 string in a positional list | The selected definition converts that same input to its own approved Python or Rust dispatch |
| Explicit direct profiles | Concrete `Operation` with nil ref | Profile-specific checks and an unchanged concrete route |

Different interfaces can choose different value shapes. Core never interprets Python keywords or Rust scalar types. The shared conversion is deliberately narrow. Other mappings need qualified input and result conversions, effects and ownership rules. No general conversion system or heterogeneous scheduler is assumed.

Direct selects a pinned endpoint or a borrowed executor without a registry. Full uses an immutable host index from catalog ID to supported pairs. Publish only `Eligibility.catalog_id` on structural updates. Missing or stale membership cannot establish capability. Scope affinity still pins an owner. Recheck the catalog, concrete namespace, authorization, remaining budget and capacity there. No availability notice is a reservation.

Direct calls are a separate configured path. Trusted dynamic reflection and named services require explicit modes. An ordinary nil-ref request cannot escape contract-bound mode. Resource controls use their own API and fences. Warmup is ordinary work under the chosen mode and may use a semantic invocation. Do not create fictitious bindings for cleanup or dynamic calls.

## D-41 · Install validation where the resource lives

1. From one reviewed OperationIR, emit public wrappers, host definition metadata and independent Python or Rust guest exports. Public functions construct semantic input. Only release installation reads `__snakebridge_definitions__/0`.
2. The host verifies the release and pins its catalog. `SnakeBridge.Authority.catalog(pin, deployment_id, modules)` builds an immutable `Core.Catalog`. Reject duplicate pairs or binding IDs before indexing. Never trust a module name, catalog or validator supplied by a request. Replacing a catalog requires a new pin and fresh endpoint approval.
3. `Catalog.prepare/2` resolves the pair. Its trusted local `Core.Definition` adapter validates input and constructs the only permissible wire operation. The host sees the actual dispatch before granting. `Admission.local/4` checks dedicated catalog approval. `Admission.check/5` checks a dynamic grant for the selected binding. It never chooses one. Do not re-resolve between admission, send and result assessment.
4. Send only the concrete `Operation` over the existing guest protocol. The guest independently checks the pair, route and native constraints. A caller-side preflight can save work but cannot replace either check.
5. The executing authority uses `Settlement.assess/2` with the same definition before publication or physical reuse. Direct dynamic replies retain structural checks and guest bounds. A correlated completion with an invalid semantic result keeps completed status, suppresses the value and quarantines the owner. An uncorrelated terminal after possible dispatch remains unknown.
6. `Settlement.resolve/2` correlates the authority receipt. Missing required assessment suppresses the value with `:missing_assessment`. Future authenticated remote replies must carry the authority verdict. A client detecting skew must withdraw trust and report it to the owner. It cannot release or quarantine a remote process itself. No checker function travels with the request.

An invoke-only executor implements the same prepare, authorization and assessment decisions locally. It needs neither Worker nor Pool. The catalog is immutable host data. No catalog lookup service, authentication server or per-call compiler is required.

## D-42 · Separate the principal from the resource owner

| Identity | Established by | Purpose |
|---|---|---|
| Principal | Trusted host ingress | Subject, optional tenant and bounded delegation reference |
| Live owner | Monitored PID or future authenticated owner session | Resource use, publication and death cleanup |
| Execution authority | Current service epoch or complete worker fence | Who may admit work and attest its outcome |
| Request, attempt and trace IDs | Calling and forwarding shells | Correlation only |

A dedicated Direct host uses `Principal.local/0`. Shared hosts install a resolver receiving the actual sender and the original owner association. Reconcile them against authenticated local session state or a trusted forwarder. A PID, tenant string or scope owner label alone cannot authenticate anyone. Warmup has an explicit owner marker. Missing, expired or revoked identities fail closed. No fallback from a failed lookup to local authority.

When per-request policy is selected, it receives `(request, authority, access)`. Access binds the attested principal to the concrete dispatch, catalog, deployment and binding. The grant covers that access and the exact current request and authority. The authority compares independent evidence, enforces ownership and repeats checks after selection. A changed principal on the same PID cannot use an existing scope. A different PID with the same principal cannot inherit it. Dedicated fenced cleanup remains possible after ordinary access is revoked.

Keep principal data out of guest frames, handles, trace baggage and user arguments. Future placement passes at most a bounded delegation reference and requires authenticated destination reattestation. Stream and durable intents record subject context for revocation and reauthorization. Future durable keys must be partitioned by authority and subject. The current jobs prototype remains single-application only. Delegated submission, active revocation fan-out and remote owner sessions are deferred.

## Evidence before implementation claims

P0 rejects pre-lowered generated requests and crossed grants. P3 observes a bad completion and quarantine without a caller validator. B1 compares both native projections for one shared input. B3 changes the subject while keeping the owner and separately changes the owner. Preserve the same eight Direct matrix rows. Future distributed and scheduling qualifications remain separate.
