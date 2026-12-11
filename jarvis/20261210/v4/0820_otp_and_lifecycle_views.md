# OTP ownership and working-state lifecycle

## Where the loop runs

```text
 Nook private supervisor
 |-- ProfileOwner / native controls / source sessions
 `-- Jarvis instance supervisor
     |-- Repo and Bootstrap
     |-- ProfileGate
     |-- LiveContext and owner query tasks
     `-- ComputeAvailability
         |-- Capacity arbitration
         |-- Oban: extraction / interpretation / memory
         `-- Interactive and live inference tasks
```

The profile owner serializes independent restriction guard, expiry floor and rolling retirement records. Native pause does not wait for the BEAM. A model outage leaves evidence and measurement advancing. If the durable discovery subtree is also down, admitted evidence advances while the last measured head shows lag. Its durable wanted/scanned cursors drive catch-up. Healthy source leases survive a compute-only restart. Restart fences old sessions and reconciles durable work. No semantic-memory failure prevents current-work interpretation.

## Working state between observations

```text
 Empty --> Measured --> Due --> Interpreting --> Current
              ^          |           |              |
              |          v           |              |
              |       Pending        |              |
              |          |           |              |
              |          +--> Due <--+              |
              +--------- newer observations -------+

 Pause / lock / restart:
     Interpreting / Pending / Current --> LastKnown
     Live-only state expires; retained reads need saved authority.

 Explicit rearm + new eligible observation:
     LastKnown --> Measured
```

Measured and interpreted cutoffs advance independently. A result is accepted at its own cutoff only under the current authority, input and revision fence. A late result cannot overwrite a newer accepted head. The live overlay is distinct from saved knowledge. Hindsight has no transition in this loop. A task can be interrupted, waiting, unresolved, active, completed or abandoned; focus is not closure. Missing task candidates remain provisional and are reconciled using independently supported later evidence.

```text
 measured unit --> pending --> processed / partial
                      |                |
                      |                +--> accepted result
                      +--> unavailable / excluded (explicit reason)

 latest head advances independently of pending older units

 host time sample --> validated --> floor advance if needed
                  |                    |
                  +--> uncertain      +--> ordinary expiry
                       pause affected disclosure / deletion
                       validate or explicit owner confirmation
```

The existing context, capacity and maintenance owners handle these transitions. Historical settlement does not replace the live focus. A clock jump alone cannot authorize destructive maintenance.
