# Security Baseline

## Authentication & Sessions

- Local email-based authentication (`identity.User`, UUID PK).
- Django password hashing and validators (`min_length=10`).
- Login failure tracking and temporary account lockout (`AUTH_MAX_FAILED_ATTEMPTS`, `AUTH_LOCKOUT_MINUTES`).
- `HttpOnly`, `SameSite=Lax` session cookies and CSRF protection across forms and HTMX.
- In production (`config.settings.production`): startup fails if `SECRET_KEY` is missing or uses dev defaults; `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, HSTS, `X-Frame-Options: DENY`, and `nosniff` are enabled.

## Authorization & Separation of Duties

- 12 composable system roles seeded via `seed_system_roles` (`system_admin`, `ims_manager`, `quality_manager`, `infosec_manager`, `env_manager`, `internal_auditor`, `lead_auditor`, `process_owner`, `document_controller`, `capa_owner`, `management_reviewer`, `observer`).
- **Documents:** Authors/owners cannot approve their own document version without a documented override reason.
- **Audits:** Starting an audit requires completed `AuditorDeclaration` records and prevents auditors from auditing their own processes without a documented compensating arrangement.
- **Reports:** Only the assigned Lead Auditor can issue an audit report; issued reports are locked as immutable.

## Append-Only Audit Trail

All material actions are recorded in `core.AuditEvent` with a SHA-256 hash chain linking each event to the previous event. ORM `save()` on existing rows, `delete()`, `QuerySet.update()`, and `QuerySet.delete()` are blocked. Integrity can be verified via `core.services.audit_events.verify_hash_chain()`.

> Note: Application-layer immutability and hash chaining make tampering detectable; database users should also be granted least privilege in production.

## File Upload Security

- Strict extension allowlist (`ALLOWED_UPLOAD_EXTENSIONS`) and max file size (`MAX_UPLOAD_SIZE_BYTES`, default 50 MB).
- Filenames are sanitized before building storage keys.
- SHA-256 checksums are computed and stored on every `DocumentVersion` and `EvidenceVersion`.
- Evidence downloads are mediated and logged in `EvidenceAccessLog`.

## Production Checklist

- [ ] Set a strong, unique `SECRET_KEY` and database/storage passwords in `.env`.
- [ ] Run behind TLS/HTTPS reverse proxy (`--profile prod` Nginx or external terminator).
- [ ] Keep PostgreSQL, Redis, and object storage admin consoles off the public internet.
- [ ] Back up **both** PostgreSQL and object storage together and test restoration regularly.
- [ ] Review vulnerability reporting steps in [SECURITY.md](../../SECURITY.md).
