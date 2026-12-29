# Migration Guide: TrustPortal V1 → QMS Engine V2

QMS Engine V2 is a clean architectural evolution of **TrustPortal V1** (`v1.0.0`, commit `0b338ce`).

> **Important:** There is **no automated in-place database migration** from V1 to V2. V2 introduces UUID primary keys, `PROTECT` foreign keys, immutable versioned records, and a redesigned framework/requirement model. Deploy V2 on a fresh database and migrate any legacy records via a one-off export/import script.

## Architectural Comparison

| Area | TrustPortal V1 (`v1.0.0`) | QMS Engine V2 (`v0.1.0-alpha`) |
|---|---|---|
| **Python / Django** | Django 5.0.7, DRF 3.15.2 | Python 3.13, Django 5.2 LTS, DRF 3.16 + `drf-spectacular` (OpenAPI 3) |
| **Dependencies** | `requirements.txt` (`pip`) | `pyproject.toml` + `uv.lock` (`uv`) |
| **Frontend** | Django templates + static CSS | Django templates + HTMX 2.x + Tailwind CSS 4 (standalone CLI, zero Node.js) |
| **Database Keys** | Integer PKs, `CASCADE` deletes | UUID v4 PKs, `on_delete=models.PROTECT`, explicit `organization_id` |
| **Standards Model** | Flat `Framework -> Clause -> Control` | Versioned `Framework -> Edition -> Clause -> Requirement` M2M `Control` |
| **Framework Packs** | Seed scripts in Python | Immutable YAML packs validated against `framework_packs/schema.json` |
| **Documents & Evidence** | Mutable `FileField` on `Evidence` | Immutable `DocumentVersion` / `EvidenceVersion` (SHA-256, `EvidenceAccessLog`), S3/MinIO or local `/media` |
| **State Transitions** | Direct model/serializer `status` updates | Domain service functions (`POST /api/v1/.../<action>/`), arbitrary `PATCH {"status": ...}` blocked |
| **Audit Trail** | Standard timestamps | Append-only `AuditEvent` table with SHA-256 hash chaining |
| **API Retries** | None | `Idempotency-Key` support via `core.IdempotencyRecord` |
| **Containers** | Postgres 15, Redis 7, Gunicorn, Celery | Postgres 16, Redis 7, `pgsty/minio` (or cloud S3 / local `/media`), Gunicorn, Celery, optional Nginx `prod` profile |

## Repository Lineage

- **V1 Source Snapshot:** Git tag `v1.0.0` (commit `0b338ce`)
- **V1 Release Notes:** [docs/releases/v1.md](../releases/v1.md)
- **V2 Release Notes:** [docs/releases/v2.md](../releases/v2.md)
- **Storage Configuration Options:** [docs/operations/storage.md](../operations/storage.md)
