# Deployment & Operations

## Docker Compose Stack

```bash
cp .env.example .env
# Edit .env with strong SECRET_KEY and passwords
docker compose up --build -d
```

For production with the included Nginx reverse proxy:

```bash
docker compose --profile prod up --build -d
```

## Initial Bootstrap

Run once after the stack is healthy:

```bash
docker compose exec web python /app/backend/manage.py createsuperuser
docker compose exec web python /app/backend/manage.py seed_system_roles
docker compose exec web python /app/backend/manage.py import_framework_pack framework_packs/iso-9001-2026/pack.yaml --install
docker compose exec web python /app/backend/manage.py import_framework_pack framework_packs/iso-iec-27001-2022/pack.yaml --install
docker compose exec web python /app/backend/manage.py import_framework_pack framework_packs/iso-14001-2026/pack.yaml --install
docker compose exec web python /app/backend/manage.py import_ims_mappings framework_packs/mappings/ims-common.yaml
```

## Health Checks

- `GET /healthz/` — verifies PostgreSQL connectivity (and Redis when `CHECK_REDIS_IN_HEALTHZ` / non-debug mode is active).

## Scheduled Tasks (Celery Beat)

- `evidence.tasks.expire_overdue_evidence` — runs daily to mark accepted evidence past `expiry_date` as `expired` and record an `AuditEvent`.

## Object Storage

See [storage.md](storage.md) for local `/media`, Backblaze B2, Cloudflare R2, AWS S3, Garage, RustFS, SeaweedFS, and `pgsty/minio` configuration.

## Backups

Always back up PostgreSQL (`pg_dump`) **and** your configured file storage (`media/`, S3 bucket, or `minio_data`) on the same schedule.
