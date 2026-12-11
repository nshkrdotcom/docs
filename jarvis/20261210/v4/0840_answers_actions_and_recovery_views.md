# Answers, actions and recovery

## A question uses current or historical evidence

```text
 Owner question or resumption request
                |
                v
 Authorize scope + freeze evidence cut
                |
     +----------+-----------+----------------+
     |                      |                |
     v                      v                v
 Working revision      SQLite / FTS5    Hindsight candidates
     |                      |                |
     |                      |         resolve exact eligible refs
     +----------+-----------+----------------+
                |
                v
 Bounded evidence and context packet
                |
                +------ model unavailable ------> Evidence-only view
                |
                v
 Local Inference / Ollixir (bounded passes)
                |
                v
 Validate claims / recheck actor, cut and grants
                |
                v
 Owner answer and citations
                |
                +------ optional exact action preview
                                  |
                                  v
                         Separate owner approval
```

A historical question may use multiple bounded evidence passes. Each model call releases capacity before the next competes. Superseded claims are historical beliefs, not current advice; all candidate evidence is eligible at the requested cut and under current restrictions. Remote ranking can change and omissions remain visible. A current-work view is already maintained before a question is asked. A passive historical suggestion uses eligible existing candidates where possible and never executes an action.

## Forgetting, expiration and recovery

```text
 Explicit owner restriction      Ordinary age or rolling expiry
           |                                  |
           v                                  v
 Fence + independent pending      Validate UTC, then persist floor or
 restriction token               exact opaque rolling-retired IDs
           |                                  |
           +---------------+------------------+
                           v
             Withdraw affected evidence/views
                           |
                           v
             Purge/recompute dependency closure
                           |
                           v
             Verify SQLite and external memory
                           |
                           v
             Reopen only eligible retained state

 Restore compatible backup:
  lock -> guard check -> stage -> apply floor + retired IDs
       -> verify closure -> rotate incarnation -> disarmed
```

A restrictive guard blocks rollback of owner forgetting and persistent restrictive retention changes, including unpinning. Routine expiration does not rotate that token. Unvalidated clock discontinuities suspend affected expiry-sensitive disclosure and destructive maintenance until time is validated or explicitly confirmed. The independent expiration state prevents backup recovery of expired or rolling-retired content. A missing or unverifiable guard, floor or retirement record keeps recovery closed. On restart retained work is last known until explicitly rearmed and updated. Live-only context cannot be restored.

```text
 Restore compatible snapshot
              |
              v
 Validate time / floor + retirement record
              |
              v
 Apply due closure while closed
              |
              v
 Disarmed; new store incarnation
              |
     +--------+------------------------+
     |                                 |
     v                                 v
 Verified forward source boundary      uncertain historical overlap
     |                                 |
     v                                 v
 authorized new events                 pause + visible coverage gap
                                        |
                                        v
                               deliberate owner reimport
                               (ordinary expiry only)
```

Automatic reconciliation cannot renew expired source identities. Explicit forget and origin restrictions remain authoritative. Recovery from an older snapshot does not silently recover unknown historical evidence.
