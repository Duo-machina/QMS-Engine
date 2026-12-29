# REST API v1 Overview

The versioned REST API is mounted under `/api/v1/`.

Interactive OpenAPI 3 documentation is served automatically via `drf-spectacular`:
- Schema JSON/YAML: `/api/schema/`
- Swagger UI: `/api/docs/`

## Conventions

- **Authentication:** Session authentication (CSRF required for mutating calls).
- **Identifiers:** UUID v4 strings; ISO 8601 UTC timestamps.
- **No arbitrary status mutation:** `PATCH {"status": "..."}` is rejected with `400 STATUS_MUTATION_FORBIDDEN`. Use explicit domain command endpoints (`POST /api/v1/.../<action>/`).
- **Idempotency:** Critical command endpoints accept an optional `Idempotency-Key` header backed by `core.IdempotencyRecord`.
- **Pagination:** Page-number pagination (`PAGE_SIZE = 25`), plus `django-filter`, search, and ordering.

## Standard Error Envelope

```json
{
  "error": {
    "code": "INVALID_STATE_TRANSITION",
    "message": "Only draft documents can be submitted for review.",
    "details": {
      "current_state": "published",
      "requested_action": "submit_for_review"
    }
  }
}
```

## Endpoint Groups

| Domain | Base Path | Key Command Actions |
|---|---|---|
| Identity | `/api/v1/identity/` | `users/me/`, `users/{id}/deactivate/` |
| Organization | `/api/v1/organization/` | `profiles/`, `departments/`, `locations/`, `teams/`, `memberships/` |
| Frameworks | `/api/v1/frameworks/` | `catalog/`, `editions/`, `installations/`, `requirements/` |
| Documents | `/api/v1/documents/` | `{id}/submit/`, `{id}/approve/`, `{id}/return/`, `{id}/publish/`, `{id}/withdraw/` |
| Evidence | `/api/v1/evidence/` | `uploads/`, `{id}/versions/`, `{id}/start-review/`, `{id}/review/` |
| Processes | `/api/v1/processes/` | `interactions/` |
| Controls | `/api/v1/controls/` | `mappings/`, `assessments/` |
| Risks | `/api/v1/risks/` | `methodologies/`, `opportunities/`, `{id}/assess/`, `{id}/treat/`, `{id}/close/` |
| Assessments | `/api/v1/assessments/` | `items/` |
| Audits | `/api/v1/audits/` | `programmes/`, `{id}/approve-plan/`, `{id}/begin-preparation/`, `{id}/generate-checklist/`, `{id}/declare-independence/`, `{id}/start/`, `{id}/responses/`, `{id}/observations/`, `{id}/submit-results/`, `{id}/validate-findings/`, `{id}/generate-report/`, `{id}/approve-report/`, `{id}/close/` |
