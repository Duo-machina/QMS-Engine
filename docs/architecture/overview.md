# Architecture Overview

QMS Engine is a **single-tenant modular monolith** built with **Django 5.2 LTS**, **Django REST Framework**, **Django templates + HTMX**, and **Tailwind CSS 4** (standalone CLI, no Node.js runtime required).

## Domain Modules (`backend/`)

| App | Responsibility |
|---|---|
| `core` | Abstract UUID/timestamp/org-owned base models, append-only `AuditEvent` hash chain, `IdempotencyRecord`, exception handler, `/healthz/`, storage helpers |
| `identity` | Custom email-based `User` (UUID PK, lockout), `UserProfile`, 12 composable system roles, scope-aware DRF permissions |
| `organization` | `Organization`, hierarchical `Department`, `Location`, `Team`, `Membership`, `Responsibility` |
| `frameworks` | `Framework`, immutable `FrameworkEdition`, `FrameworkInstallation`, `Clause`, `Requirement`, `GuidanceReference`, `AuditQuestionTemplate`, `FrameworkRelationship`, transactional YAML importer |
| `documents` | Controlled `Document`, immutable `DocumentVersion`, `DocumentApproval`, separation-of-duties lifecycle service |
| `evidence` | `EvidenceRecord`, immutable `EvidenceVersion` (SHA-256), `EvidenceReview`, `EvidenceAccessLog`, explicit M2M link tables, expiry Celery task |
| `processes` | `Process`, `ProcessVersion`, `ProcessInteraction` |
| `controls` | `Control`, `RequirementControlMap`, `ProcessControlMap`, `ControlAssessment` |
| `risks` | Configurable per-framework `RiskMethodology`, `Risk`, `RiskAssessment`, `RiskTreatment`, `RiskControl`, separate `Opportunity` & `OpportunityAction` |
| `assessments` | `ReadinessAssessment` and `AssessmentItem` |
| `audits` | `AuditProgramme`, `Audit`, `AuditScope`, `AuditCriteria`, `AuditAssignment`, `AuditorDeclaration`, `AuditChecklist`, `AuditQuestion`, `AuditResponse`, `AuditSample`, `AuditObservation`, `AuditEvidenceLink`, `AuditFinding`, immutable issued `AuditReport` |

## Layering Rule

1. **Views & serializers** handle HTTP parsing, auth, and serialization only.
2. **Application services (`services/`)** own all lifecycle transitions, separation-of-duties checks, independence rules, and transactions.
3. **Domain models** enforce UUID primary keys, `on_delete=models.PROTECT` on audit-relevant foreign keys, explicit `organization_id` ownership, and DB uniqueness constraints.

## Key State Machines

- **Controlled Documents:** `draft → internal_review → approved → published → withdrawn` (with `return` back to `draft` and new versions always spawning a fresh `DocumentVersion`).
- **Evidence:** `submitted → under_review → accepted | rejected`, `accepted → expired` (via Celery beat).
- **Risks:** `identified → assessed → treatment_planned → closed` (with mandatory closure rationale).
- **Internal Audits:** `draft → planned → in_preparation → in_progress → findings_review → report_draft → report_review → issued → closed`. Closing an audit does **not** close its findings.

## Framework Pack Architecture

Standard data lives in versioned YAML packs under `framework_packs/` validated against `framework_packs/schema.json` — never hardcoded in Python models. No copyrighted ISO standard text is redistributed.
