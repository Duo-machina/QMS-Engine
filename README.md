# QMS Engine

Open-source, self-hosted **Integrated Management System (IMS) and Internal Audit Engine** built and maintained by Duo-machina under the **Apache License 2.0**.

Initially centred on:

- **ISO 9001:2026** — Quality Management System (QMS)
- **ISO/IEC 27001:2022 (+ Amendment 1:2024)** — Information Security Management System (ISMS)
- **ISO 14001:2026** — Environmental Management System (EMS)

> **Important licensing notice:** QMS Engine software is licensed under Apache 2.0. It does **not** redistribute copyrighted ISO standard text. Included framework packs provide structured clause metadata, original explanatory guidance, and original audit question templates.

## Architecture

- **Backend:** Django 5.2 LTS + Django REST Framework + `drf-spectacular` (OpenAPI 3)
- **Frontend:** Django templates + HTMX 2.x + Tailwind CSS 4 (standalone CLI, zero Node.js dependency)
- **Database:** PostgreSQL 16 (UUID PKs, `PROTECT` foreign keys, explicit `organization_id`)
- **Storage:** MinIO / S3-compatible object storage with SHA-256 integrity checks
- **Async:** Celery 5 + Redis 7
- **Packaging:** `pyproject.toml` + `uv` (`uv.lock`)
- **Auth:** Local email-based authentication (no external IdP required)
- **Deployment:** Single-organization self-hosted Docker Compose

## Quick Start (Docker Compose)

```bash
cp .env.example .env
# Edit .env and set a strong SECRET_KEY and passwords
docker compose up --build
```

Services:
- App & UI: `http://localhost:8000/`
- OpenAPI docs: `http://localhost:8000/api/docs/`
- Health check: `http://localhost:8000/healthz/`
- MinIO Console (dev): `http://localhost:9001/`

Create an administrator and import the three initial framework packs:

```bash
docker compose exec web python backend/manage.py createsuperuser
docker compose exec web python backend/manage.py seed_system_roles
docker compose exec web python backend/manage.py import_framework_pack framework_packs/iso-9001-2026/pack.yaml --install
docker compose exec web python backend/manage.py import_framework_pack framework_packs/iso-iec-27001-2022/pack.yaml --install
docker compose exec web python backend/manage.py import_framework_pack framework_packs/iso-14001-2026/pack.yaml --install
docker compose exec web python backend/manage.py import_ims_mappings framework_packs/mappings/ims-common.yaml
```

## Local Development (`uv`)

```bash
uv sync --all-groups
uv run python backend/manage.py migrate
uv run pytest
uv run ruff check backend tests
uv run mypy backend
```

## Documentation

- Specification: [docs/specifications/Plan_ISO_Audit_Engine.md](docs/specifications/Plan_ISO_Audit_Engine.md)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security: [SECURITY.md](SECURITY.md)

## Non-Negotiable Engineering Principles

1. **No silent record mutation** — Approved documents, issued audit reports, and evidence versions are immutable.
2. **No arbitrary state updates** — All lifecycle transitions run through domain services (`POST /api/v1/.../<action>/`).
3. **Human-controlled compliance** — Software assists auditing; certification and closure decisions belong to authorized humans.
4. **No copyrighted ISO text** — Framework packs contain original guidance and references only.
5. **Single-tenant with explicit ownership** — No SaaS coupling; zero runtime dependency on Duo-machina infrastructure.
