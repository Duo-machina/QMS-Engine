# QMS Engine Documentation

Authoritative engineering documentation for **QMS Engine** (`Duo-machina/QMS-Engine`).

| Folder | Contents |
|---|---|
| [specifications/](specifications/) | Product & engineering specification ([Plan_ISO_Audit_Engine.md](specifications/Plan_ISO_Audit_Engine.md)) |
| [architecture/](architecture/) | Modular monolith layout, domain boundaries, state machines, and core design principles ([overview.md](architecture/overview.md)) |
| [api/](api/) | REST API v1 conventions, error envelope, idempotency, OpenAPI docs, and endpoint map ([overview.md](api/overview.md)) |
| [security/](security/) | Auth, RBAC, append-only `AuditEvent` hash chain, upload validation, and production checklist ([overview.md](security/overview.md)) |
| [operations/](operations/) | Deployment, backups, and object storage backends ([storage.md](operations/storage.md), [deployment.md](operations/deployment.md)) |
| [migration/](migration/) | TrustPortal V1 → QMS Engine V2 architectural comparison & guide ([v1-to-v2.md](migration/v1-to-v2.md)) |
| [releases/](releases/) | Release notes for [TrustPortal V1 (`v1.0.0`)](releases/v1.md) and [QMS Engine V2 (`v0.1.0-alpha`)](releases/v2.md) |
