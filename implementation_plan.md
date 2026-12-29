# QMS Engine — Implementation Plan (Phases 0–4)

## Goal Description

Build **QMS Engine** (`Duo-machina/QMS-Engine`), an independent, open-source (Apache 2.0), single-tenant Integrated Management System (IMS) and Internal Audit Engine covering **Phases 0 through 4** of [Plan_ISO_Audit_Engine.md](file:///c:/Users/DELL/Documents/GitHub/QMS-Engine/docs/specifications/Plan_ISO_Audit_Engine.md).

The engine will be designed fresh around a modular monolith in **Django 5.2 LTS + DRF + Django templates + HTMX + Tailwind CSS 4 (standalone CLI)**, backed by **PostgreSQL 16, Redis 7, Celery 5, and MinIO (S3-compatible)**. It retains the clean operational conventions from `trustportal` (`docker/entrypoint.sh`, container healthchecks, Gunicorn, WhiteNoise, `django-filter`, Celery worker/beat separation) while upgrading the domain architecture to:

- UUID primary keys, `PROTECT` deletion semantics on audit-relevant foreign keys, and explicit `organization_id` ownership on business records.
- Service-layer domain state machines (no arbitrary `PATCH {"status": ...}` endpoints).
- Append-only `AuditEvent` trail with a SHA-256 hash chain.
- Strict separation between **Requirements** (standard data packs) and **Controls** (organizational mechanisms).
- Immutable versioning for controlled documents and evidence objects with SHA-256 integrity checks.
- Full internal audit lifecycle with auditor independence rules, sampling, interviews, observations, validated findings, and immutable issued reports.

## User Review Required

> [!IMPORTANT]
> **Copyright & Framework Pack Boundary:** The three initial YAML framework packs (`iso-9001-2026`, `iso-iec-27001-2022`, `iso-14001-2026`) will contain complete clause structures (Clauses 4–10 + Annex A / domain items) paired exclusively with **original explanatory guidance, control suggestions, and audit question templates**. No copyrighted ISO standard text will be reproduced.

> [!IMPORTANT]
> **Single-Tenant with Explicit Organization Ownership:** Each deployment serves one organization (with Duomachina as the first operational deployment). Multi-tenant SaaS isolation and billing are intentionally omitted, while `organization_id` remains explicit on core models to keep the data model unambiguous and portable.

> [!NOTE]
> **First Migration Discipline:** The custom email-based `identity.User` model will be created and registered in `AUTH_USER_MODEL` before the first migration is generated.

---

## Architecture Overview

```mermaid
flowchart TB
    U[Users & Auditors] --> UI[Django Templates + HTMX + Tailwind 4]
    API[REST API /api/v1/ + OpenAPI] --> APP
    UI --> APP[Django 5.2 LTS Modular Monolith]

    subgraph Domains["Core Domains (Phases 0–4)"]
        CORE[core: AuditEvent, Exceptions, Services]
        IAM[identity: User, Role, Scope Permissions]
        ORG[organization: Org, Dept, Location, Team]
        FW[frameworks: Registry, Editions, Clauses, YAML Importer]
        PROC[processes & controls: Mappings & Assessments]
        DOC[documents & evidence: Immutable Versions & SHA-256]
        RISK[risks & assessments: Configurable Scoring & Opportunities]
        AUD[audits: Programmes, Plans, Checklists, Sampling, Reports]
    end

    APP --> Domains
    Domains --> DB[(PostgreSQL 16)]
    DOC --> OBJ[(MinIO / S3 Storage)]
    APP --> REDIS[(Redis 7)]
    REDIS --> CELERY[Celery Worker & Beat]
    CELERY --> DB
    CELERY --> OBJ
```

### Alignment with `trustportal`

| Pattern | From `trustportal` | Upgrade in `QMS-Engine` |
|---|---|---|
| Packaging | `requirements.txt` (`pip`) | `pyproject.toml` + `uv` (`uv.lock`), Python 3.13 |
| Django / DRF | Django 5.0.7, DRF 3.15.2 | Django 5.2 LTS, DRF + `drf-spectacular` (OpenAPI 3) |
| Ops / Containers | `docker/entrypoint.sh`, Postgres/Redis healthchecks, Gunicorn, WhiteNoise, Celery worker/beat | Kept + upgraded to Postgres 16, MinIO (S3), optional Nginx reverse proxy profile |
| Primary Keys & FKs | Integer PKs, `CASCADE` deletes | UUID v4 PKs, `PROTECT` on audit-relevant relationships |
| State Changes | Direct model/serializer `status` updates | Explicit domain service functions returning transitions + recording `AuditEvent` |
| Evidence | Mutable `FileField` on `Evidence` | `EvidenceRecord` + immutable `EvidenceVersion` (MinIO key, SHA-256, MIME, size) |
| Standards | Flat `Framework -> Clause -> Control` | `Framework -> Edition -> Clause -> Requirement` mapped M2M to `Control` |

---

## Proposed Changes

### Phase 0 — Repository Foundation, Packaging, Containers & Core Platform

Establish a clean, deployable skeleton with CI, security defaults, custom user model, append-only audit trail, UI shell, and OpenAPI docs.

#### [MOVE] `Plan_ISO_Audit_Engine.md` → `docs/specifications/Plan_ISO_Audit_Engine.md`
Move the existing specification into the repository's structured documentation tree.

#### [NEW] Root & Infrastructure Files
- `LICENSE` (Apache License 2.0)
- `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `.env.example`, `.gitignore`
- `pyproject.toml` & `uv.lock` — Python `>=3.13`, dependencies:
  - Runtime: `django>=5.2,<5.3`, `djangorestframework`, `drf-spectacular`, `django-filter`, `psycopg[binary]`, `celery[redis]`, `redis`, `django-storages[s3]`, `boto3`, `whitenoise`, `gunicorn`, `pyyaml`, `jsonschema`, `python-decouple`, `dj-database-url`, `django-htmx`
  - Dev: `pytest`, `pytest-django`, `pytest-cov`, `ruff`, `mypy`, `django-stubs`, `djangorestframework-stubs`, `factory-boy`
- `Dockerfile` — Multi-stage build using `python:3.13-slim` + `uv` + standalone Tailwind CSS 4 CLI binary to compile `static/css/app.css` (zero Node.js dependency)
- `docker-compose.yml` — Services: `db` (`postgres:16-alpine`), `redis` (`redis:7-alpine`), `minio` (`minio/minio`), `minio-init` (creates bucket once), `web` (Gunicorn), `worker` (Celery), `beat` (Celery Beat), and `nginx` (under `prod` profile)
- `infrastructure/docker/entrypoint.sh` — DB wait, migrate check, collectstatic, exec command
- `infrastructure/nginx/default.conf` — Reverse proxy template with security headers & upload size limit
- `scripts/build_css.py` — Helper to run standalone Tailwind CSS 4 CLI for local dev
- `.github/workflows/ci.yml` — Ruff lint/format, `mypy`, `pytest` with Postgres service, migration check (`makemigrations --check --dry-run`), and framework pack schema validation

#### [NEW] Django Project (`backend/`)
- `backend/manage.py`
- `backend/config/settings/{base.py,development.py,test.py,production.py}`
  - Production settings enforce non-default `SECRET_KEY`, `DEBUG=False`, secure/HTTP-only cookies, CSRF trusted origins, CSP headers, and S3/MinIO storage.
- `backend/config/{urls.py,celery.py,asgi.py,wsgi.py}`
- `backend/core/`:
  - `models/base.py` — `UUIDModel`, `TimestampedModel`, `OrganizationOwnedModel` abstract bases
  - `models/audit_event.py` — Append-only `AuditEvent` with `actor`, `action`, `object_type`, `object_id`, `outcome`, `reason`, `request_id`, `ip_address`, `user_agent`, `before_state`, `after_state`, `previous_event_hash`, `event_hash` (overrides `save()`/`delete()` to reject mutations on existing rows)
  - `services/audit_events.py` — `record_event(...)` helper computing SHA-256 chain hash inside transaction
  - `services/exceptions.py` — `DomainError`, `InvalidStateTransition`, `IndependenceViolation`, `PermissionDeniedError`
  - `api/exception_handler.py` — Consistent JSON error envelope `{"error": {"code", "message", "details"}}`
  - `api/urls.py` — `/api/v1/` router root + `drf-spectacular` schema & Swagger UI at `/api/schema/` and `/api/docs/`
  - `middleware.py` — Request ID + client metadata context for `AuditEvent`
  - `health.py` — `/healthz/` endpoint checking DB & Redis connectivity
  - `storage.py` — MinIO/S3 helpers + server-side SHA-256 calculation and MIME/size validation
- `templates/base/base.html`, `templates/base/sidebar.html`, `templates/components/` — Responsive operational workspace shell with HTMX 2.x, Tailwind CSS 4 compiled stylesheet, consistent status badges, toast/alert partial, and pagination/filter components.

---

### Phase 1 — Identity, Organization & Framework Registry (with 3 Full Original Packs)

#### [NEW] `backend/identity/`
- Custom `User` model (`AbstractUser` subclass, email as `USERNAME_FIELD`, UUID PK, `is_active` deactivation preserving history)
- `UserProfile` (`employee_code`, `job_title`, `status`)
- `Role` (12 system-managed roles from spec: System Administrator, IMS Manager, Quality Manager, Information Security Manager, Environmental Manager, Internal Auditor, Lead Auditor, Process Owner, Document Controller, CAPA Owner, Management Reviewer, Read-only Observer — composable per user)
- `UserRole` (`user`, `role`, `scope_type`, `scope_id`, `effective_from`, `effective_to`)
- `permissions.py` — 3-layer permission helpers (role permissions, scope permissions, object permissions) + DRF permission classes
- Local auth views (login, logout, password change, password reset) with rate-limiting/lockout fields and `AuditEvent` logging
- API: `/api/v1/identity/users/`, `/api/v1/identity/roles/`
- UI: Login, User Management, Role Assignment

#### [NEW] `backend/organization/`
- `Organization` (`name`, `legal_name`, `registration_number`, `industry`, `timezone`, `status`)
- `Department` (hierarchical `parent` FK, unique `code` per org)
- `Location` (`name`, `address`, `operational_scope`, `status`)
- `Team` (`department` FK, `name`, `description`)
- `Membership` (`user`, `department`, `team`, `effective_from`, `effective_to`)
- `Responsibility` (`user`, `department`/`process` ref, `responsibility_type`)
- API: `/api/v1/organization/`, `/departments/`, `/locations/`, `/teams/`, `/memberships/`
- UI: Organization profile, Department hierarchy tree, Locations, Teams & Memberships

#### [NEW] `backend/frameworks/`
- `Framework` (`code`, `name`, `publisher`)
- `FrameworkEdition` (`framework`, `edition`, `pack_version`, `published_on`, `status`, `amendment_metadata`, `is_immutable`)
- `FrameworkInstallation` (`organization`, `framework_edition`, `adopted_on`, `status`)
- `Clause` (`edition`, `parent`, `clause_number`, `title`, `sequence`, unique per edition+parent+number)
- `Requirement` (`clause`, `requirement_code`, `title`, `interpretation`, `requirement_type`: `requirement`/`guidance`/`informative`/`organizational_interpretation`)
- `GuidanceReference` (`requirement`, `reference_type`, `content`, `source_reference`)
- `AuditQuestionTemplate` (`requirement`, `question`, `question_type`, `audit_objective`, `expected_evidence`)
- `FrameworkRelationship` (`source_requirement`, `target_requirement`, `relationship_type`: `equivalent`/`related`/`partial_overlap`)
- `FrameworkImportLog` (tracks pack checksum, dry-run/commit status, report JSON, actor)
- **Framework Pack Schema & Transactional Importer**:
  - `framework_packs/schema.json` — Formal JSON Schema validating pack metadata, clauses, requirements, original guidance, audit templates, and cross-framework mappings.
  - `backend/frameworks/services/importer.py` — Dry-run validation, duplicate detection, edition immutability guard, single-transaction import, and detailed import report.
  - Management command: `python manage.py import_framework_pack <path> [--dry-run] [--install]`
- API: `/api/v1/frameworks/`, `/editions/`, `/installations/`, `/requirements/`
- UI: Framework browser, navigable clause tree, requirement detail with guidance & linked controls/cross-framework mappings

#### [NEW] Initial Original YAML Framework Packs (`framework_packs/`)
All three packs use strictly **original** guidance and audit question templates (zero copyrighted ISO text):
- `framework_packs/iso-9001-2026/pack.yaml` — Full Clauses 4–10 hierarchy reflecting ISO 9001:2026 structure (context, leadership/quality culture/ethics, planning distinguishing risks & opportunities, support, operation, performance evaluation, improvement)
- `framework_packs/iso-iec-27001-2022/pack.yaml` — Full Clauses 4–10 (including Amendment 1:2024 climate-action consideration notes) + Annex A control domains (A.5 Organizational, A.6 People, A.7 Physical, A.8 Technological)
- `framework_packs/iso-14001-2026/pack.yaml` — Full Clauses 4–10 hierarchy reflecting ISO 14001:2026 environmental management structure
- `framework_packs/mappings/ims-common.yaml` — Cross-framework IMS mappings linking shared Clauses 4–10 requirements across QMS, ISMS, and EMS

---

### Phase 2 — Controlled Documents & Evidence Management

#### [NEW] `backend/documents/`
- `Document` (`organization`, `document_code`, `title`, `document_type`, `owner`, `current_version`, `status`)
- `DocumentVersion` (`document`, `version_number`, `storage_key`, `checksum_sha256`, `mime_type`, `size_bytes`, `original_filename`, `created_by`, `created_at`) — immutable once submitted/approved
- `DocumentApproval` (`document_version`, `approver`, `decision`, `decision_at`, `comments`)
- **State Machine** (`services/lifecycle.py`): `draft → internal_review → approved → published → superseded | withdrawn → archived`
  - Enforces separation of duties (author/submitter cannot approve own document unless compensating override recorded with justification).
  - Editing a published document spawns a new `DocumentVersion` in `draft`.
- API: `/api/v1/documents/`, `/versions/`, `/approvals/` + explicit command endpoints (`/submit/`, `/approve/`, `/return/`, `/publish/`, `/withdraw/`)
- UI: Document register, upload/new-version workflow, review/approval queue, version history

#### [NEW] `backend/evidence/`
- `EvidenceRecord` (`organization`, `title`, `source_type`, `owner`, `classification`, `expiry_date`, `status`)
- `EvidenceVersion` (`evidence`, `version_number`, `storage_key`, `checksum_sha256`, `mime_type`, `size_bytes`, `original_filename`, `collected_at`, `uploaded_by`) — immutable
- `EvidenceReview` (`evidence_version`, `reviewer`, `decision`, `reviewed_at`, `comments`)
- `EvidenceAccessLog` (`evidence_version`, `user`, `action`, `timestamp`, `request_metadata`)
- **Explicit M2M link tables** (no `GenericForeignKey` for core traceability):
  - `RequirementEvidenceLink` (`evidence_version`, `requirement`, `relationship_type`, `created_by`)
  - `ControlEvidenceLink` (`evidence_version`, `control`, `relationship_type`, `created_by`)
  - `RiskEvidenceLink` (`evidence_version`, `risk`, `relationship_type`, `created_by`)
- **State Machine** (`services/lifecycle.py`): `submitted → under_review → accepted | rejected`, `accepted → expired | superseded`, `expired → under_review`, `superseded → archived`
- **Dual Upload Flow**:
  - UI: Server-mediated multipart upload validated for MIME type, extension, size limit, SHA-256 computed, stored in MinIO.
  - API: Two-step flow (`POST /api/v1/evidence/uploads/` returns upload ticket/target; `POST /api/v1/evidence/{id}/versions/` verifies object in MinIO, computes SHA-256, validates MIME/size, and creates the `EvidenceVersion`).
- Celery task for periodic expiry checks (marking overdue evidence versions as `expired` and logging `AuditEvent`).
- API: `/api/v1/evidence/`, `/uploads/`, `/{id}/versions/`, `/{id}/reviews/`, `/{id}/download/`
- UI: Evidence repository, upload modal (HTMX), version lineage & download with access logging, review queue

---

### Phase 3 — Processes, Controls & Risk/Opportunity Management

#### [NEW] `backend/processes/`
- `Process` (`organization`, `code`, `name`, `owner`, `department`, `purpose`, `inputs`, `outputs`, `status`)
- `ProcessVersion` (`process`, `version`, `description`, `effective_from`, `approved_document`)
- `ProcessInteraction` (`source_process`, `target_process`, `interaction_type`, `description`)
- API: `/api/v1/processes/`, `/{id}/versions/`
- UI: Process register, detail view with inputs/outputs/interactions/owner/controls

#### [NEW] `backend/controls/`
- `Control` (`organization`, `code`, `name`, `description`, `control_type`, `owner`, `status`)
- `RequirementControlMap` (`requirement`, `control`, `mapping_strength`, `rationale`)
- `ProcessControlMap` (`process`, `control`, `implementation_notes`)
- `ControlAssessment` (`control`, `assessor`, `result`, `assessed_at`, `notes`)
- API: `/api/v1/controls/`, `/{id}/assessments/`, `/api/v1/requirements/{id}/controls/`
- UI: Control library, M2M mapping matrix (requirements ↔ controls ↔ processes), effectiveness assessment log

#### [NEW] `backend/risks/`
- `RiskMethodology` (`organization`, `name`, `framework_area`: `quality`/`security`/`environmental`, `likelihood_scale`, `impact_scale`, `scoring_formula`, `thresholds`, `version`) — avoids forcing QMS, ISMS, and EMS into a single universal scoring model
- `Risk` (`organization`, `code`, `title`, `description`, `category`, `process`, `owner`, `status`)
- `RiskAssessment` (`risk`, `methodology`, `likelihood`, `impact`, `score`, `assessment_type`: `inherent`/`residual`, `assessed_by`, `assessed_at`)
- `RiskTreatment` (`risk`, `treatment_type`, `plan`, `owner`, `due_date`, `status`)
- `RiskControl` (`risk`, `control`, `relationship_type`)
- `Opportunity` (`organization`, `code`, `title`, `description`, `expected_benefit`, `owner`, `status`)
- `OpportunityAction` (`opportunity`, `action`, `owner`, `due_date`, `status`)
- **State Machine** (`services/lifecycle.py`): `identified → assessed → treatment_planned → treatment_in_progress → monitoring → closed` (reassessment returns to `assessed`; closure requires recorded rationale)
- API: `/api/v1/risks/`, `/{id}/assessments/`, `/{id}/treatments/`, `/api/v1/opportunities/`
- UI: Risk register (filterable by QMS/ISMS/EMS), Risk scoring matrix partial, Opportunity register, Treatment & residual risk tracker

---

### Phase 4 — Assessments & Internal Audit Engine

The centerpiece operational milestone allowing Duomachina to plan, execute, review, and issue a complete internal audit end-to-end.

#### [NEW] `backend/assessments/`
- `ReadinessAssessment` (`organization`, `title`, `framework_edition`, `scope`, `owner`, `status`, `created_at`)
- `AssessmentItem` (`assessment`, `requirement`, `result`, `notes`, `assessed_by`, `assessed_at`)
- API & UI: Gap/readiness assessment workspace linked to framework requirements and evidence.

#### [NEW] `backend/audits/`
Models:
- `AuditProgramme` (`organization`, `name`, `period_start`, `period_end`, `objectives`, `owner`, `status`)
- `Audit` (`programme`, `audit_code`, `title`, `lead_auditor`, `scope_summary`, `planned_start`, `planned_end`, `actual_start`, `actual_end`, `status`)
- `AuditScope` (`audit`, `departments` M2M, `locations` M2M, `processes` M2M, `framework_editions` M2M)
- `AuditCriteria` (`audit`, `requirement`, `criteria_notes`) — preserves exact edition/requirement used at audit time
- `AuditAssignment` (`audit`, `user`, `role`: `lead_auditor`/`auditor`/`auditee`/`observer`)
- `AuditorDeclaration` (`assignment`, `no_conflict_confirmed`, `conflict_details`, `compensating_arrangement`, `declared_at`)
- `AuditChecklist` (`audit`, `title`, `version`, `status`)
- `AuditQuestion` (`checklist`, `requirement`, `question`, `question_type`, `audit_objective`, `expected_evidence`, `verification_method`, `mandatory`, `sequence`) — supports one-click generation from installed `AuditQuestionTemplate`s for the audit's criteria
- `AuditResponse` (`question`, `result`: `conforming`/`nonconforming`/`partially_conforming`/`not_applicable`/`not_verified`/`further_investigation`, `response_notes`, `auditor`, `responded_at`)
- `AuditSample` (`response`, `sample_methodology`, `sample_description`, `sample_reference`, `result`)
- `AuditObservation` (`audit`, `description`, `classification`, `process`, `evidence_reference`, `recorded_by`, `recorded_at`)
- `AuditEvidenceLink` (`audit`, `response` nullable, `evidence_version`, `relationship_type`, `linked_by`)
- `AuditFinding` (`audit`, `finding_code`, `requirement`, `classification`: `major_nc`/`minor_nc`/`observation`/`ofi`, `title`, `description`, `objective_evidence`, `owner`, `status`: `draft`/`submitted`/`validated`/`returned`) — foundation ready for Phase 5 CAPA
- `AuditReport` (`audit`, `version`, `executive_summary`, `conclusion`, `status`, `approved_by`, `approved_at`, `is_immutable`, `amendment_of`)

Domain Services & Rules (`backend/audits/services/`):
- `planning.py`: Programme creation, audit creation, scope/criteria builder, checklist generator from `AuditQuestionTemplate`, `approve_plan()`
- `independence.py`: Enforces auditor independence (cannot audit own process/work; requires `AuditorDeclaration`; flags conflicts; allows documented compensating arrangement for small teams with `AuditEvent` trail)
- `execution.py`: `start_audit()` (requires approved plan, scope, criteria, dates, assigned auditors & declarations), record responses, samples, observations, link immutable `EvidenceVersion`s
- `review.py`: `submit_for_findings_review()`, validate/return findings, `generate_report_draft()`, `submit_report_for_review()`, `approve_and_issue_report()` (lead auditor only; freezes report as immutable), `close_audit()` (explicitly does not auto-close open findings)

State Machine:
```text
draft → planned → in_preparation → in_progress → findings_review → report_draft → report_review → issued → closed
```
(with controlled return transitions: `findings_review → in_progress`, `report_review → report_draft`).

API:
- `/api/v1/audit-programmes/`
- `/api/v1/audits/` + explicit command endpoints:
  - `POST /api/v1/audits/{id}/approve-plan/`
  - `POST /api/v1/audits/{id}/begin-preparation/`
  - `POST /api/v1/audits/{id}/start/`
  - `POST /api/v1/audits/{id}/assignments/{aid}/declare-independence/`
  - `POST /api/v1/audits/{id}/generate-checklist/`
  - `POST /api/v1/audits/{id}/responses/`
  - `POST /api/v1/audits/{id}/observations/`
  - `POST /api/v1/audits/{id}/submit-results/`
  - `POST /api/v1/audits/{id}/validate-findings/`
  - `POST /api/v1/audits/{id}/generate-report/`
  - `POST /api/v1/audits/{id}/approve-report/`
  - `POST /api/v1/audits/{id}/close/`
  - `POST /api/v1/audits/{id}/findings/`
- All mutating command endpoints support `Idempotency-Key` header handling via a lightweight `core.IdempotencyRecord` model.

UI:
- Overview Dashboard showing real domain counts (upcoming audits, audits in progress, open findings by classification, evidence awaiting review, evidence expiring, risks awaiting reassessment, recent `AuditEvent`s — **no arbitrary "compliance %" score**).
- **Dedicated Internal Audit Workspace** (`/audits/<id>/`) with HTMX tabs:
  1. Overview
  2. Scope & Criteria
  3. Audit Team & Independence Declarations
  4. Checklist & Responses (with inline evidence linking)
  5. Evidence Collected
  6. Interviews & Sampling
  7. Observations
  8. Findings
  9. Report (structured printable HTML view + approval/amendment controls)
  10. Review & Approval History

---

## Verification Plan

### Automated Tests
Run inside Docker Compose (or local venv with Postgres):
1. **Lint & Type Check**:
   - `uv run ruff check backend tests`
   - `uv run ruff format --check backend tests`
   - `uv run mypy backend`
2. **Migrations & Schema**:
   - `uv run python backend/manage.py makemigrations --check --dry-run`
   - `uv run python backend/manage.py check --deploy` (with production settings)
3. **Framework Pack Validation**:
   - `uv run python backend/manage.py import_framework_pack framework_packs/iso-9001-2026/pack.yaml --dry-run`
   - `uv run python backend/manage.py import_framework_pack framework_packs/iso-iec-27001-2022/pack.yaml --dry-run`
   - `uv run python backend/manage.py import_framework_pack framework_packs/iso-14001-2026/pack.yaml --dry-run`
4. **Test Suite (`pytest`)**:
   - Unit tests for all domain state machines (documents, evidence, risks, audits)
   - Integrity tests verifying:
     - `AuditEvent` cannot be updated/deleted via ORM; hash chain validates
     - Approved/published documents cannot be overwritten
     - Evidence versions are immutable and retain SHA-256 checksums
     - Auditor cannot start an audit without independence declarations or audit their own process without documented override
     - Issued `AuditReport` is immutable; closing an audit does not close open findings
     - Arbitrary `PATCH {"status": "..."}` is rejected with `400`/`405`
   - Security & permission tests for role/scope/object enforcement, inactive user login rejection, file upload MIME/size rejection
   - Full integration acceptance test walking the Phase 0–4 lifecycle end-to-end

### Manual Verification
1. Clean `docker compose up --build` from scratch; confirm `/healthz/` returns healthy for DB & Redis and MinIO bucket is created.
2. Open `/api/docs/` and verify OpenAPI 3 documentation renders all `/api/v1/` endpoints and command routes.
3. Log in as seeded admin, configure Organization/Departments/Locations/Teams, create an Internal Auditor & Process Owner.
4. Install all three framework packs and browse Clauses 4–10 + Annex A and cross-framework mappings in the UI.
5. Create a controlled document, upload a file to MinIO, verify author cannot self-approve, approve as Document Controller, publish, then create v2.
6. Upload evidence, verify SHA-256 stored and access logged on download, link to a requirement and control.
7. Create a Risk with a framework-specific methodology, score inherent risk, add treatment and residual assessment.
8. Run a complete Internal Audit in the Audit Workspace: plan → declare independence → generate checklist → record responses/samples/observations → attach evidence version → raise & validate a finding → issue immutable report → close audit and confirm finding remains open.
