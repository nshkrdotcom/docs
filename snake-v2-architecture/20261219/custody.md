# Evolving Sub without changing generated clients

[Architecture amendment](README.md) · [Execution](execution.md)

A borrowed executor needs no process custody. For a managed guest the word direct has two independent uses. Worker.Direct routes to one endpoint. Sub Direct controls a process for a VM lifetime. A direct call can use a persistent service. A pool can manage volatile subprocesses. Neither choice determines framing, language or whether an invocation is a durable job.

## Composition points

| Host selects | Minimum source additions | What changes at runtime |
|---|---|---|
| Borrowed backend | Core and the supplied executor | Invoke directly. No acquisition or shutdown protocol |
| Existing guest | Worker and selected binding | Authenticate, attach and pin |
| VM-bound child | extensions/snakepit_sub plus sibling sub/apps/sub | Host owner holds Sub handle, monitors and revokes, binding attaches to authenticated launch |
| Recoverable launch with reclaim | Future Sub provider for Worker.Lifecycle.Provider | Persist intent, reconcile, inspect and reclaim under exclusive authority before replacement |
| Surviving service with adoption | Future adoption coordinator plus capable binding | Prove exclusive transfer, rotate credentials and re-establish service readiness before issuing new contexts |
| Embedded Rust | Explicit local executor and generated native target | No process dependency. Require separate fault-domain approval |

Choose the adapter at Mix composition and inject the provider and binding at host startup. Keep transport dependencies out of custody packages and Sub dependencies out of Worker and Core. The present source adapter requires Elixir 1.20 because Sub does. No need to raise the baseline for unrelated deployments. If future Sub exposes independent mode through the same package, a sibling provider module can live in that extension. Split the package only for distinct dependencies or release constraints.

## Which guarantees can change?

Worker.Custody.check compares requested lifetime, containment and recovery action with provider facts. An OS name or installed version is insufficient. A host requiring tree containment can accept a future stronger Linux deployment without changing Glim. A capability probe is provisional. Confirm the actual session and fail closed before admission if the host could not supply the requested scope. A failed check after launch still requires cleanup. Do not infer survival from a detached console, or resumability from survival. An independent profile is not an automatic upgrade for a privacy-sensitive observer.

Keep the mapping from Sub capability names and cleanup receipts to policy inside the adapter. Provider probes, launch evidence, session handles, monitor references, OS identifiers and secrets are local effects. Never encode these in generated descriptors or portable target IDs. If Sub adds authenticated channels, descriptors or bulk buffers, implement optional binding or transfer adapters separately. A Sub-provided channel may eliminate a socket without changing the exported operation.

## Reclaim versus resume

The current Owned contract reconciles prior workloads to absence. A future Sub provider can implement that contract after stable identity, persistent intent, bounded inspection, exclusive authority, inventory and proven reclamation exist. This alone does not allow adoption. Avoid changing the meaning of reconcile for existing providers.

For a surviving service, require a separate opt-in adoption path. Before reconciliation destroys anything, classify the recorded workload under its original declared policy. Acquire exclusive authority with a new epoch. Match immutable workload identity, approved release, actual containment and peer identity. Fence the old controller at the service, rotate launch credentials, negotiate fresh sessions, then publish a new endpoint and approved fence. If exclusive transfer cannot be proved, quarantine and resolve custody. Do not start a competing worker or turn an ambiguous call into a retry.

Preserve durable job identities via the job store. Invalidate old client routes, scopes, cursors and stream credits unless a future protocol proves their individual continuity. Restart collection only under fresh authorization and record coverage gaps. A surviving PDF indexer may finish an accepted job while Menu Nook is offline. A locked desktop observer must cease acquisition even when the same Sub installation supports independent workers.

## Migration rule

Change desired policy on a new deployment generation. Drain and retire the previous owner under its original rules. Keep old recovery adapters available until their inventory is empty. If rolling back a provider that has persistent records, reconcile those records before disabling it. No live conversion of Direct handles into durable receipts. No generated API, interface fingerprint or transport change solely because a custody provider changed.
