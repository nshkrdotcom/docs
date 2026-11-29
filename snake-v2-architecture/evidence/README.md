# Evidence provenance

This directory contains multiple distinct evidence generations. Do not aggregate passing test counts across snapshots or apply them to the delivered working trees.

| Record | Scope |
|---|---|
| [current-source-inventory.json](current-source-inventory.json) | Exact uploaded architecture and plan archive identities; original and remediated repository SHA-256, per-file inventories and changed paths. |
| [remediated-static-checks.json](remediated-static-checks.json) | Fresh archive CRC, selected Git entry metadata/content comparison and Python AST observations on the actual remediated ZIPs. |
| [post-remediation-documentation-checks.json](post-remediation-documentation-checks.json) | Lexical/local link and archive-content checks on this documentation edition. |
| [pre-remediation-source-inventory.json](pre-remediation-source-inventory.json) | Prior owner-adjudicated edition's input hashes, retained byte-for-byte under a historical name. |
| [current-audit/](current-audit/) | Historical independent audit test log, input hashes, probe script and output, unchanged from the adjudicated revision. The probes assert defects on their original baseline, not passing acceptance. |
| [source_inventory.json](source_inventory.json) and other original evidence | Earlier skeleton snapshot records and logs, retained unchanged. |

No native build, application execution, test suite, live Systemd proof, schema generation, Weld projection, package installation or interoperability qualification was run in this documentation edition. Python AST parsing is static, not execution. See [validation](../validation.md) and [implementation status](../implementation-status.md).
