# Changelog

All notable changes to **QMS Engine** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-12-29 (Pre-release `v0.1.0-alpha`)

Initial **QMS Engine V2** foundation covering Phases 0–4 of the engineering specification.

### Added
- **Phase 0 — Foundation & Infrastructure:** Python 3.13 + `uv` (`pyproject.toml`/`uv.lock`), Django 5.2 LTS, DRF + `drf-spectacular` (OpenAPI 3), Celery 5 + Redis 7, PostgreSQL 16, Docker Compose (`pgsty/minio` & `pgsty/mc` + optional Nginx `prod` profile), standalone Tailwind CSS 4 CLI build, GitHub Actions CI, Apache 2.0 `LICENSE`, append-only SHA-256 hash-chained `AuditEvent` trail, `IdempotencyRecord`, standardized error envelope, and `/healthz/`.
- **Phase 1 — Identity, Organization & Frameworks:** Custom email-based `User` model (UUID PK, lockout), 12 composable system roles (`seed_system_roles`), `Organization`/`Department`/`Location`/`Team`/`Membership`/`Responsibility`, versioned `Framework -> Edition -> Clause -> Requirement` registry, transactional YAML pack importer (`import_framework_pack`, `import_ims_mappings`).
- **3 Original ISO YAML Framework Packs (no copyrighted ISO text):**
  - `iso-9001-2026` (34 clauses, 32 requirements, 32 audit question templates)
  - `iso-iec-27001-2022` (+ Amd 1:2024 notes; 35 clauses, 34 requirements, 34 audit question templates)
  - `iso-14001-2026` (28 clauses, 24 requirements, 24 audit question templates)
  - Shared IMS cross-framework mappings (`framework_packs/mappings/ims-common.yaml`)
- **Phase 2 — Controlled Documents & Evidence:** Immutable `DocumentVersion` lifecycle with separation of duties; immutable `EvidenceVersion` (SHA-256 checksum, `EvidenceReview`, `EvidenceAccessLog`), explicit M2M link tables, dual upload flow (UI server-mediated + API two-step `/uploads/` + `/versions/`), and Celery expiry task.
- **Phase 3 — Processes, Controls & Risks:** `Process`/`ProcessVersion`/`ProcessInteraction`, `Control` M2M mappings and assessments, configurable per-framework `RiskMethodology`, `Risk`/`RiskAssessment`/`RiskTreatment`, and separate `Opportunity` register.
- **Phase 4 — Assessments & Internal Audit Engine:** `ReadinessAssessment`, `AuditProgramme`, `Audit`, `AuditScope`, `AuditCriteria`, `AuditAssignment`, `AuditorDeclaration` (independence enforcement), checklist generator, `AuditResponse`, `AuditSample`, `AuditObservation`, `AuditEvidenceLink`, `AuditFinding`, immutable issued `AuditReport`, and tabbed HTMX Audit Workspace UI.
- **Documentation:** Complete `docs/` tree (`architecture`, `api`, `security`, `operations`, `migration`, `releases`, `specifications`).

### Fixed
- Replaced removed Docker Hub `minio/minio` & `minio/mc` images with drop-in `pgsty/minio:latest` & `pgsty/mc:latest`.
- Installed `uv` from PyPI in `Dockerfile` to avoid `ghcr.io` anonymous token denials and removed redundant `# syntax=docker/dockerfile:1`.
- Added `--ignore css/input.css` to `collectstatic` in `entrypoint.sh` for WhiteNoise compatibility with Tailwind CSS 4 source files.

## [1.0.0] — TrustPortal V1 (Legacy)

Historical baseline preserved via the `v1.0.0` Git tag (commit `0b338ce`, Django 5.0.7, `requirements.txt`). See [docs/releases/v1.md](docs/releases/v1.md) and [docs/migration/v1-to-v2.md](docs/migration/v1-to-v2.md).
