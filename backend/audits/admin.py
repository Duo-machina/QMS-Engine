from django.contrib import admin

from audits.models import (
    Audit,
    AuditAssignment,
    AuditChecklist,
    AuditCriteria,
    AuditEvidenceLink,
    AuditFinding,
    AuditObservation,
    AuditorDeclaration,
    AuditProgramme,
    AuditQuestion,
    AuditReport,
    AuditResponse,
    AuditSample,
    AuditScope,
)

for model in (
    AuditProgramme,
    Audit,
    AuditScope,
    AuditCriteria,
    AuditAssignment,
    AuditorDeclaration,
    AuditChecklist,
    AuditQuestion,
    AuditResponse,
    AuditSample,
    AuditObservation,
    AuditEvidenceLink,
    AuditFinding,
    AuditReport,
):
    admin.site.register(model)
