# 09 — Owned containment and durable custody

[Diagram atlas](README.md) · [Architecture](../README.md) · [D-09](../decisions.md#d-09-owned-custody-requires-positive-containment-and-exclusive-authority) · [Interfaces](../interfaces.md)

## Current source — Sub-backed custody boundary

```mermaid
flowchart TD
    H["Host approves exact target and provider"] --> E["Snakepit Worker.Guest"]
    E --> A{Custody policy}
    E --> C{PG2 channel}
    C -->|default or agent| S["Managed stdio"]
    C -->|local only| U["Linux BEAM socket or explicit relay"]
    A -->|Linked| L["snakepit_sub / Sub"]
    L --> V["Original VM witness and native Direct guardian"]
    A -->|Independent| I["snakepit_sub_ind / SubInd"]
    I --> D["Private persisted original intent"]
    I -->|local| P["SubInd.Local (apps/sub) and approved installation"]
    I -->|remote| A2["Agent via authenticated TLS"]
    P --> N["subd_ind on execution host"]
    A2 --> N
    V --> F["Foreign workload"]
    N --> G["Original independent workload"]
    F --> Q["Original-domain cleanup evidence"]
    G --> Q
```

The deployment selects placement and lifetime. Stdio carries guest frames through the guardian. Local IPC retains managed pipes for launch and diagnostics. After the PID-bound credential exchange and stdin close receipt, serial calls use the selected IPC channel. A broken channel terminates that client. Only matching custody evidence discharges physical debt.

Linked has no durable launch record, no Independent lease or reattachment. The guardian follows the original VM and proves the requested containment within platform limits. Snakepit requires group containment on Linux and Job containment on Windows for this linked adapter; escaped Linux processes remain outside the process-group guarantee. Generic Sub can also offer root-only ownership, which is not equivalent. The selected adapter translates evidence, not foreign semantics.

```mermaid
sequenceDiagram
    participant E as Worker.Guest / Independent adapter
    participant R as Private local intent
    participant S as SubInd / native authority
    participant G as Original workload
    E->>S: Plan exact identity and START bytes
    E->>R: Exclusively persist anchor, raw bytes and claim and sync
    E->>S: Prepare original reservation
    E->>S: Connect with original claim
    E->>S: START once
    S->>G: Launch approved target
    E->>S: Observe custody, establish PG2 session and renew
    Note over E,S: After controller loss, inspect and reclaim original identity without another START
    E->>S: Terminate / reconcile original domain
    S-->>E: Matching confirmed cleanup or unresolved evidence
    alt Confirmed
        E->>R: Sync matching terminal proof
        E->>S: Forget local handle / registration
        E->>R: Retire local intent
    else Unresolved
        E->>R: Retain intent and refuse replacement
    end
```

The Independent adapter's `Snakepit.Managed.Intent` stores a bounded private JSON record (anchor, exact raw launch bytes, claim, TTL, containment, deployment and release) with appended synced confirmation. The provider's own native inventory remains authoritative; forgetting the local handle does not delete the native terminal catalog. Local/remote records preserve original route, namespace, session and containment. Reclaim never restores interrupted computation or old handles. Exact Sub internals remain in Sub; see Pit `guides/custody_port.md` and Sub `docs/maintenance.md`.

---

**Retained alternative owned-provider design (Systemd).** Sections 1–7 below describe the generic attached/owned distinction and a possible Systemd implementation, including its proposed durable schema and authentication. This provider is not present in the inspected repositories. Its record format, cgroup operations, launch proof and manager-domain locks are not the Sub/SubInd contract or current deployment instructions.

## 1. Ownership and authority

Snakepit supports owned and attached workers. Ownership determines who may launch, control and reclaim the operating-system containment. Both modes use the same authenticated execution and resource contracts. The session, containment and admission authorities remain distinct.

| Authority | Owner | Contract |
| --- | --- | --- |
| Desired topology | Host application | Declare execution targets, providers, recovery stores and trust policy. |
| Custody | Lifecycle | Establish exclusive control over original launch obligations, retain receipts and authorize recovery. |
| Containment | Lifecycle provider | Persist intent, launch, inspect and reclaim the exact controlled containment. |
| Channel and peer identity | Binding | Authenticate the peer and session; verify launch-bound proof for owned workers. |
| Readiness and admission | Endpoint | Admit only under current session, custody (when owned), readiness and eligibility facts. |
| Foreign execution and resources | Guest | Own the execution lifetime, objects, managed activity and logical cleanup. |

```mermaid
flowchart TB
    H["Host topology and trust policy"] --> M{Ownership mode}
    subgraph O["Owned worker"]
        L["Lifecycle custodian"] --> S["Durable recovery store"]
        L --> P["Containment provider"]
        P --> U["Controlled containment"]
        U --> G["Owned guest"]
        P -. original receipt .-> L
        L -. current custody and launch claim .-> E["Endpoint"]
        E --> B["Binding"]
        B <-->|Authenticated session and launch proof| G
    end
    subgraph A["Attached worker"]
        X["Endpoint"] --> Y["Binding"]
        Y <-->|Authenticated session| Z["External guest"]
        Q["External operator"] -. OS authority .-> Z
    end
    M -->|Owned| L
    M -->|Attached| X
```

An attached Endpoint can withdraw admission, revoke local routes and abandon its session. It acquires no authority to stop or reclaim the external process. An owned Endpoint requires both exclusive custody of the original containment and authenticated proof relating the executing peer to that launch. A durable record, manager receipt, network connection or guest lease alone cannot establish owned readiness.

## 2. Systemd containment profile

The systemd provider requires systemd 254 or later and unified cgroup v2. Its containment identity is the original service unit and assigned control-group subtree associated with a unique durable intent. The deployment supplies a supported Linux environment, private recovery directory, explicit workload account and executable, bounded controller operations and the required system-manager and cgroup permissions.

```mermaid
flowchart TD
    L["Lifecycle custodian"] --> M["Systemd system manager"]
    M --> U["Original service unit"]
    U --> C["Original control-group subtree"]
    C --> G["Guest process"]
    C --> D["Controlled descendants"]
    U -. unit identity, invocation and job evidence .-> I["Provider inspection"]
    C -. population and containment evidence .-> I
    I --> L
```

The service uses cgroup-wide lifetime and termination semantics. Automatic manager restart is disabled; a new owned launch is a new authorized intent. Workload command, account, optional working directory/environment file, stop budget, memory limit and task limit are declared inputs. The provider's inspection and reclamation guarantees cover controlled descendants within the assigned subtree, not adversarial code capable of escaping containment. PID-only termination, process exit, or port availability does not supply equivalent containment evidence.

A provider establishes the relevant manager domain, original unit and containment identities, pending manager jobs and cgroup state under current exclusive authority. A receipt identifies the controlled launch; it is not proof that the guest protocol is ready or that arbitrary foreign effects are quiescent.

## 3. Durable custody identity and record

The recovery store holds immutable launch intents representing outstanding physical custody obligations. It is separate from desired topology, invocation settlement and foreign object state. Each record identifies the original launch and remains an obligation until its containment has been positively resolved and the record durably retired.

### Record schema

`snakepit.systemd.intent/1` uses a bounded, uncompressed ETF map with string keys. Its containment identity algorithm is `etf-sha256/1`. The closed record shape is:

| Field | Meaning |
| --- | --- |
| `format` | `snakepit.systemd.intent/1`. |
| `identity_algorithm` | `etf-sha256/1`. |
| `manager_domain` | Original Systemd manager domain, `system`. |
| `store_namespace` | Original custody namespace. |
| `id` | Unique launch intent ID. |
| `unit` | Original resolved service unit. |
| `control_group`, `cgroup_root` | Original resolved containment and inspection root. |
| `launch_proof_ref` | Nonsecret credential identifier, `snakepit-launch-proof`. |
| `user`, `command` | Workload account and absolute executable argv. |
| `working_directory`, `environment_file` | Explicit optional workload inputs. |
| `stop_timeout_ms` | Bounded stop operation budget. |
| `memory_max_bytes`, `max_tasks` | Containment resource limits. |

The unit identity derives from the lowercase SHA-256 digest of deterministic ETF of the original `{store_namespace, id}` tuple. The original resolved unit and control group are recorded. Compatible readers validate and preserve these original identities under the recorded algorithm and namespace; current desired defaults cannot redefine an existing obligation.

Records are limited to 1,048,576 bytes and decoded with safe, uncompressed ETF and bounded value validation. Unknown formats, incompatible identity algorithms, invalid fields, unsafe paths and conflicting aliases fail closed. The store and its records are private; launch credential bytes are not durable record fields. A record establishes a recovery obligation, not exclusive authority by possession alone.

### Durable publication

```mermaid
sequenceDiagram
    participant L as Lifecycle
    participant S as Recovery store
    participant M as Systemd manager
    L->>L: Establish current authority and validate launch inputs
    L->>L: Allocate original intent and containment identity
    L->>S: Create private same-filesystem staged record
    L->>S: Write complete record and sync file
    L->>S: Atomically publish final name without overwrite
    L->>S: Sync recovery directory
    alt Durable final intent established
        L->>M: Launch exact recorded intent with launch credential
        M-->>L: Reply or uncertain submission
        L->>M: Inspect original unit, jobs and containment
        M-->>L: Verified receipt or unresolved obligation
    else Final intent absent or durability uncertain
        L->>L: Withhold launch and reconcile store
    end
```

Publication uses an exclusive private staged file, file synchronization, atomic non-overwriting publication and directory synchronization on a filesystem with the required durability semantics. A staged name is not a final active intent. A matching final intent is recognized only under its original authority; a conflicting final record is never overwritten. Launch is prohibited before final publication is durable.

A lost manager reply leaves the original launch potentially active. The custodian resolves that original intent before authorizing another launch; it does not infer non-launch from timeout. Interrupted staging and final-record obligations are reconciled separately.

## 4. Launch-bound peer authentication

The owned session must authenticate both the channel peer and its relationship to the actual controlled launch. Lifecycle supplies a fresh launch-scoped secret to the workload and makes it available for the authorized owned claim. The Systemd profile provisions it from a private ephemeral credential source through `LoadCredential=snakepit-launch-proof:<private source>`. The durable record contains only the nonsecret credential identifier.

```mermaid
sequenceDiagram
    participant L as Lifecycle
    participant M as Systemd manager
    participant E as Endpoint
    participant B as Binding
    participant G as Guest channel
    L->>M: Launch durable intent with private credential
    M->>G: Deliver launch credential
    M-->>L: Original containment receipt
    L->>L: Verify containment and current custody
    L->>E: Authorized launch claim material
    E->>B: Connect owned profile
    B->>G: Authenticated Hello with launch challenge
    G-->>B: Worker, incarnation, session, capabilities and launch proof
    B->>B: Verify channel, compatibility and proof
    B-->>E: Verified fenced peer identity
    E->>L: Associate verified peer with original receipt
    alt Current custody and launch-bound identity match
        L-->>E: Authorized owned claim
        L->>L: Clear unneeded claim secret
        E->>E: Establish readiness under workload policy
    else Invalid or unresolved identity
        E->>E: Withhold admission
        L->>L: Retain original custody obligation
    end
```

The owned Hello proof uses this ordered identity tuple:

```text
launch_challenge, worker_id, incarnation_id, session_id
```

Each field is UTF-8 encoded, prefixed by its unsigned 32-bit big-endian byte length. The proof is the lowercase hexadecimal encoding of HMAC-SHA256 over the concatenation of the four length-prefixed fields under the launch secret. The Binding verifies the proof against the current challenge and authenticated Hello identities. Lifecycle correlates the verified peer to its original containment receipt and current custody.

The selected channel authentication policy applies independently of launch proof. Launch proof establishes possession within the deployment's credential-isolation boundary; the trusted manager and containment profile establish the relationship to the actual launch. A shared application token, matching worker name, address, unrelated authenticated peer or stale proof does not establish that relationship. Secret material is scoped to launch and authorized claim establishment; command lines, persistent records, status, errors and telemetry must not disclose it.

## 5. Owned readiness and withdrawal

```mermaid
flowchart TD
    D["Durable original intent"] --> C{Exclusive custody current?}
    C -->|Yes| R{Original containment receipt verified?}
    R -->|Yes| P{Authenticated peer and launch proof valid?}
    P -->|Yes| H{Compatible live session?}
    H -->|Yes| W{Workload readiness and required policy satisfied?}
    W -->|Yes| A["Eligible for Endpoint admission"]
    C -->|No or unknown| U["Unavailable"]
    R -->|No or unknown| U
    P -->|No or unknown| U
    H -->|No or unknown| U
    W -->|No or unknown| U
```

Readiness is a conjunction of current facts, not a one-time launch event. Endpoint retains final admission authority and enforces invocation, scope, deadline and capability requirements. Loss of any required authority or identity withdraws eligibility. Loss of Binding or host authority does not erase the original durable launch obligation.

Planned withdrawal follows the Endpoint's drain and scope policy. Unresolved execution, publication or logical cleanup follows the incarnation safety contract in [resource publication and recovery](08_publication_and_recovery.md). Custody survives either path until the containment is positively resolved.

## 6. Reconciliation and reclamation

Before admitting owned workers, the custodian reconciles every declared recovery store, including stores with no currently desired workers. Read-only inventory identifies obligations; authorized reconciliation validates the original namespace, record, containment identity and current exclusive authority before acting. An unreadable, unknown or conflicting record remains an unresolved obligation.

```mermaid
stateDiagram-v2
    [*] --> IntentDurable
    IntentDurable --> LaunchUncertain: launch submitted
    IntentDurable --> Reclaiming: reconcile abandoned intent
    LaunchUncertain --> Contained: verified original receipt
    LaunchUncertain --> Unresolved: uncertain launch or identity
    Contained --> Ready: owned readiness established
    Contained --> Reclaiming: authorized withdrawal
    Ready --> Draining: planned withdrawal
    Ready --> Unresolved: loss of authority or execution safety
    Draining --> Reclaiming: drain and scope policy settled
    Draining --> Unresolved: unresolved execution or cleanup
    Unresolved --> Reclaiming: current authority and validated original intent
    Reclaiming --> Absent: positive absence and no pending launch
    Reclaiming --> Unresolved: uncertainty or authority loss
    Absent --> Retired: durable retirement under current authority
    Absent --> Unresolved: retirement not established
    Retired --> [*]
```

The custody states describe the launch obligation, not the caller outcome or finalizer state. The provider may physically reclaim a contained unsafe incarnation under current exclusive authority without establishing logical cleanup success.

```mermaid
sequenceDiagram
    participant E as Endpoint
    participant L as Lifecycle
    participant S as Recovery store
    participant M as Systemd manager
    E->>E: Withdraw admission and fence affected routes
    E->>L: Retirement or unresolved incarnation
    L->>S: Resolve original durable intent
    L->>L: Validate original identity and current exclusive authority
    L->>M: Inspect original unit, containment and pending jobs
    alt Authorized reclamation required
        L->>M: Stop or reclaim exact original containment
        M-->>L: Stop and inspection evidence
    end
    L->>M: Establish positive absence and no pending launch
    alt Absence and current authority established
        L->>S: Retire original record and sync directory
        L-->>E: Reclamation and retirement established
    else Evidence or authority unresolved
        L->>L: Retain custody obligation
        L-->>E: Unavailable
    end
```

```mermaid
flowchart TD
    I["Inspect original recorded identity"] --> A{Current exclusive authority?}
    A -->|Yes| J{No pending launch or conflicting manager job?}
    J -->|Yes| C{Positive absence of original unit and containment?}
    C -->|Yes| R["Retire record durably"]
    A -->|No or unknown| U["Preserve obligation"]
    J -->|No or unknown| U
    C -->|No or unknown| U
    R --> D{Retirement durability confirmed?}
    D -->|Yes| F["Custody resolved"]
    D -->|No or unknown| U
```

No failed lookup, missing manager reply, elapsed stop timeout, local supervisor exit or disconnected socket supplies positive absence. Authority loss prevents unilateral reclamation; it never authorizes termination or duplicate launch. Resolved records alone may be retired to bound the active store. Positive physical reclamation remains distinct from successful Python finalization and rollback of external effects.

## 7. Failure and compatibility contracts

| Condition | Required behavior |
| --- | --- |
| Interrupted record publication | Withhold launch until final intent durability is established. Reconcile staged names separately. |
| Uncertain launch reply | Preserve original intent and inspect original identities; no duplicate launch from missing reply. |
| Launch-proof or peer mismatch | No owned readiness; preserve custody over actual controlled containment. |
| Involuntary session or controller loss | Withdraw eligibility; retain both incarnation-safety facts and custody obligations. |
| Authority lost during recovery | Stop unilateral mutation and preserve unresolved obligation. |
| Unknown format, corruption, unsafe paths or conflicting identities | Fail closed without discarding outstanding obligations. |
| Compatible reader | Preserve original record semantics, manager domain and resolved identities independently of product release. |
| Positive absence and no pending launch under current authority | Retire the record durably; report physical and logical cleanup facts separately. |

Compatible releases use the same record contract. A reader for a different identity algorithm or record format requires explicit compatibility or migration semantics preserving the original obligation. Product release compatibility alone does not grant concurrent controller authority, permit unsafe record conversion or migrate live handles.

The initial design uses verified replacement after unresolved uncertainty. Clean retained-incarnation handoff requires the positive conditions in [publication and recovery](08_publication_and_recovery.md), including valid custody and peer identity. Future distributed authority transfer follows the [distributed execution contract](../future/05-distributed-execution.md): placement changes do not transfer custody without exclusive authority and positive fencing at the controlled resource.

Next: [Wire protocol and compatibility](10_wire_and_compatibility.md).
