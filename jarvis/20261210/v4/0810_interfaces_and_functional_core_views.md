# Interfaces and the functional core

## How an authorized source becomes context

```text
 Nook source session
        |
        v
 Gate: open_source / authorize_read
        |
        +-----------------------+--------------------------+
        |                                                  |
        v                                                  v
 Retained admit                                    Live observe
        |                                                  |
 SQLite commit + receipt                         Volatile apply + receipt
        |                                                  |
        v                                                  v
 Durable measured context                        LiveContext (RAM only)
        |                                                  |
        +-----------------------+--------------------------+
                                v
                 Pure context and task decisions
                                |
                                v
                 Local Completion adapter
                                |
                                v
                 Validated proposal / reducer
                     |                    |
                     v                    v
         Accepted retained state    Fenced live overlay
                     |
                     v
        Eligible semantic selection -> Hindsight adapter
```

The two lanes share ordered context and validation, not receipts or retention authority. Reuse one completion only when the inputs, purpose and eligible disclosure are identical. A saved inference uses independently retained evidence alone; a richer volatile response is never promoted by copying it. The pure core returns proposed operations. Runtime rechecks the current fence and commits or discards the result. Owner current_work queries do not enqueue inference. A correction creates an immutable revision and updates eligible semantic state. Current task indexes reference an actual accepted task revision.

```text
  Source identity + ordered context        Owner facts
                  |                            |
                  +-------------+--------------+
                                v
             Context.observe / partition / associate
                                |
                         measured units
                                |
                                v
              Completion -> WorkingState.reduce
                                |
                 +--------------+--------------+
                 v                             v
       task state at E, cut K          coverage settlement
                 |                             |
                 +--------------+--------------+
                                v
                       existing SQLite Repo
```

E is the effective-time bound, K the admission/knowledge cut. The reducer retains independently supported transitions and does not turn duplicate source representations into additional executions.
