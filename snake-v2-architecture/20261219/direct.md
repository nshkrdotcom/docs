# Direct and Full execution

> **Status:** original December 19 design amendment with current-source corrections. See the [current source baseline](../current-state.md) for the actual December 24 implementation and qualification boundaries; retain the design targets beyond that subset.


[First build](../initial-build.md) · [Package graph](../diagrams/02_source_graph.md) · [Deployment](../full-system.md)

Select `snakebridge` and the chosen custody adapter, or `snakepit` and the adapter directly. Direct is an API, not a separate Mix app. Full with explicit `pool: false` delegates to Direct; named managed composition is a separate `snakepit_runtime` choice. The host selects the topology at construction. Calling a generated function cannot change it.

## What runs

A linked Direct client owns one pinned Worker.Guest endpoint, one local Sub session with one Port, one native guardian and one external guest. The endpoint holds the mutable execution lane. The guest binding consists of parser state and functions inside that endpoint. It advances on bounded I/O completions, control events and deadlines. No additional per-call process, dispatch task, intermediate proxy, listener, pool, guest lease heartbeat or database is required for Linked stdio. The source consumer asserts exactly two additional persistent BEAM processes and one Port per client over the started-app baseline.

Create N explicit clients for N independent serial lanes. Select the desired context at the caller. Each client has one ordinary slot and reserved capacity for progress and stop. Reject excess calls with `busy`. Never accumulate a hidden queue. Full configured with `pool: false` and the same pinned profile has the same runtime inventory. Idle linked clients perform no guest polling or lease renewal.

Independent stdio uses the same endpoint with a SubInd binding. The Independent adapter (`Snakepit.Managed.Intent`) reserves one private record before prepare. The endpoint renews custody with the native guardian, then renews the guest session through PG2. The earlier send time bounds local admission. No endpoint or session can authorize replay. See [custody](custody.md).

## Executor contract

The following signatures describe the Elixir surface. The values shown are illustrative.

```elixir
# conceptual public types; retain existing structs and field validation
%Core.Target{authority_id: "local", selector: {:worker, "math"}, node: :local}
%Core.Request{request_id: id, attempt_id: attempt, budget_ms: 30_000,
  operation: %Core.Invocation{ref: %Core.OperationRef{...}, input: value},
  trace: trace, scope: nil, requirements: nil}

@callback invoke(Core.Target.t(), Core.Request.t(), keyword()) :: Core.Outcome.t()
@callback open_scope(Core.Target.t(), owner_id, keyword()) :: {:ok, Core.Scope.t()} | {:error, Core.Error.t()}
@callback release(Core.Target.t(), Core.Scope.t(), [Core.Handle.t()], keyword()) :: Core.Outcome.t()
@callback close_scope(Core.Target.t(), Core.Scope.t(), keyword()) :: Core.Outcome.t()
@callback describe(Core.Target.t(), keyword()) :: {:ok, Core.Eligibility.t()} | {:error, Core.Error.t()}
@callback subscribe(Core.Target.t(), pid(), keyword()) :: {:ok, subscription, pid(), Core.Eligibility.t()} | {:error, Core.Error.t()}
@callback unsubscribe(Core.Target.t(), subscription, keyword()) :: :ok
```

Only `invoke/3` is required. Offer the three resource callbacks together and the three eligibility callbacks together. Subscriber PIDs and monitor references stay local. The host binds trusted options and the authenticated principal. A target carries a logical selector and a route hint. Passing a context to another process does not transfer resource ownership.

## Startup and invocation

1. Prepare an immutable catalog, release, engine, binding and capability intersection once. Acquire asynchronously and check the actual workload identity and containment. Complete PG2 Hello with the expected release, deployment, worker, guest incarnation, session and domain. Expose readiness only after all checks succeed. A call during startup is rejected.
2. At entry, create a request ID, a distinct attempt ID and trace. Set one monotonic deadline. Pit and Bridge default to 5 seconds. The maximum is 24 hours. Each queue, connect, write and wait consumes the same budget.
3. Resolve the semantic `Invocation` against the selected approved Definition. Check authorization, live ownership, exact argument structure, capabilities, limits and capacity. Lower to the selected `Operation` only at the authority. Cache immutable validation work and keep dynamic checks per attempt. A dynamic export requires an explicit trusted policy.
4. Reserve the slot and transition to possibly dispatched **before** a handoff can have effects. Encode once. Submit bounded chunks and drain output on credit. Track exact completions, retain partial frame state and release acknowledged bytes once. Keep diagnostics separate from the protocol stream. Never block the endpoint while waiting for guest bytes.
5. Correlate the reply to the binding, request, attempt, original trace, release and operation. Verify the entire result and preflight encoding before publishing references. The authority assesses validity and safety. Freeze the caller outcome once. Keep the slot charged until exact settlement or justified retirement.

The pure transition functions take explicit events, clock readings and identities and return state plus bounded effects. The endpoint performs effects and supplies evidence back to those functions. Keep the parser, execution attempt and owner decisions separate while sharing the same event loop. A stalled invocation must still allow timeout, shutdown and cleanup to progress.

## Outcomes

| Status | Required evidence | What the caller can infer |
|---|---|---|
| `rejected` | The attempt could not have reached the effect boundary. | A new attempt may use the remaining budget after correcting the cause. |
| `completed` | A correlated terminal receipt from the selected execution. | Inspect the result or foreign exception and its validity. An invalid completed result requires quarantine. |
| `unknown` | Dispatch was possible and terminal evidence is missing or unreliable. | Reconcile the original attempt. Automatic replay, hedging and rerouting are unsafe. |

A timeout can yield either rejection or uncertainty depending on dispatch. Cancellation acknowledges intent. It proves neither physical cleanup nor execution settlement. A receipt arriving after the caller outcome freezes is a separate observation. A missing cache entry cannot establish that work never ran.

## Resource lifetime

A scope binds `authority_id`, `authority_epoch`, `domain_id`, `domain_epoch`, `id`, `owner_id`, `generation` and a pool hint. A handle names that authority, domain and owner plus scope ID and generation, handle ID and kind. Require exact matches at admission and mutation. A pool hint never confers access.

Monitor the original local owner. On owner loss close admission, settle outstanding operations or quarantine the domain, and release only proven references. A lost scope-open reply yields `scope_open_unknown` with correlation IDs and no usable descriptor. An inaccessible domain is unavailable. Only evidence of retirement or a mismatched generation establishes a stale handle. Stop waits within its cleanup budget and exposes unresolved custody independently of the invocation result.
