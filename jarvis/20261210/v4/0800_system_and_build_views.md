# System and build views

## The running system

```text
 Authorized desktop context             Application adapters
 Input / window / UIA / frames           LSP / Git / browser / files
               |                                     |
               +------------------+------------------+
                                  v
 +---------------------------------------------------------------+
 | Menu Nook Desktop: one BEAM                                   |
 | Nook host / native interlock                                  |
 |              |                                                |
 |              v                                                |
 | Jarvis evidence / context ------------> SQLite / FTS5         |
 |              |                              ^                 |
 |              v                              |                 |
 | Continuous cognition <--> Inference/Ollixir |                 |
 |              |                       |      |                 |
 |              v                       |      |                 |
 | Accepted working knowledge ----------|------+                 |
 |              |                       |                        |
 |              +--> current work/UI   |                        |
 |              |                       |                        |
 | Eligible memory selections           |                        |
 +--------------+-----------------------+------------------------+
                |                       |
                v                       v
      Hindsight / PostgreSQL       Local model server
                |
                +---- attributable historical candidates ---> Jarvis
```

Nook owns Windows observation and hosting. Jarvis interprets the authorized context before durable memory selection. Hindsight is a separate memory service; it is not required for current-work interpretation. SQLite stores accepted evidence, task state and lineage. Inference/Ollixir is shared by ongoing cognition and explicit questions. Local computation and memory capacity are separately measured. No private data enters unapproved destinations.

## How the repositories become the installed pair

```text
 Jarvis Blitz workspace       Nook provider SDK
           |                          |
           v                          |
 apps/jarvis Mix package              |
           |                          |
    staged code + migrations          |
           +------------+-------------+
                        v
          Nook examples/desktop/mix.exs
                        |
                        v
             Desktop release with Jarvis
                        |
 Menu Nook Win32 sources ---> Native shell executable
                        |             |
                        +------+------+
                               v
                    Paired release manifest
```

The default build stages the complete Jarvis package in the Nook Desktop release. The named generic provider build omits Jarvis. Windows APIs stay behind the Nook host and native executable. Use verified paired build inputs and installed dependency identities. Install verifies the signed pair. First unlocked owner launch creates the profile and starts the built-in desktop source after verification. Later owner launches use the same startup path with the existing profile. Each fresh Gate begins closed until the native handshake completes.

```text
 Observations -> measured context -> primary interpretation units
                                          |               |
                                          v               v
                                    latest head      pending history
                                          |               |
                                          +-------+-------+
                                                  v
                                        existing local model
                                                  |
                                        accepted claims / coverage
```

Latest-head freshness does not imply complete coverage. The existing deferred workload handles eligible pending historical units. Durable memory uses independently supported accepted claims, not a copied short-lived inference.
