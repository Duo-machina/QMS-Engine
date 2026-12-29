from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from audits.models import (
    Audit,
    AuditAssignment,
    AuditChecklist,
    AuditCriteria,
    AuditQuestion,
    AuditScope,
)
from core.services import InvalidStateTransition, record_event
from frameworks.models import AuditQuestionTemplate


def ensure_scope(audit: Audit) -> AuditScope:
    scope, _ = AuditScope.objects.get_or_create(audit=audit)
    return scope


def approve_plan(*, audit: Audit, actor, comment: str = "") -> Audit:
    if audit.status != Audit.Status.DRAFT:
        raise InvalidStateTransition(
            "Only draft audits can have their plan approved.",
            details={"current_state": audit.status, "requested_action": "approve_plan"},
        )
    if not audit.criteria.exists():
        raise InvalidStateTransition(
            "Add at least one audit criterion (requirement) before approving the plan."
        )

    with transaction.atomic():
        before = {"status": audit.status}
        AuditAssignment.objects.get_or_create(
            audit=audit,
            user=audit.lead_auditor,
            defaults={"role": AuditAssignment.Role.LEAD_AUDITOR},
        )
        audit.status = Audit.Status.PLANNED
        audit.plan_approved_by = actor
        audit.plan_approved_at = timezone.now()
        audit.save(update_fields=["status", "plan_approved_by", "plan_approved_at", "updated_at"])
        record_event(
            action="audits.plan_approved",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            reason=comment,
            before_state=before,
            after_state={"status": audit.status},
        )
    return audit


def begin_preparation(*, audit: Audit, actor) -> Audit:
    if audit.status != Audit.Status.PLANNED:
        raise InvalidStateTransition(
            "Audit must be planned before beginning preparation.",
            details={"current_state": audit.status, "requested_action": "begin_preparation"},
        )
    with transaction.atomic():
        before = {"status": audit.status}
        audit.status = Audit.Status.IN_PREPARATION
        audit.save(update_fields=["status", "updated_at"])
        record_event(
            action="audits.preparation_started",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            before_state=before,
            after_state={"status": audit.status},
        )
    return audit


def generate_checklist_from_criteria(
    *, audit: Audit, actor, title: str | None = None
) -> AuditChecklist:
    """Build a checklist from installed AuditQuestionTemplate records for audit criteria."""
    criteria_req_ids = list(
        AuditCriteria.objects.filter(audit=audit).values_list("requirement_id", flat=True)
    )
    templates = AuditQuestionTemplate.objects.filter(
        requirement_id__in=criteria_req_ids
    ).select_related("requirement")

    with transaction.atomic():
        last = audit.checklists.order_by("-version").first()
        version = (last.version + 1) if last else 1
        checklist = AuditChecklist.objects.create(
            audit=audit,
            title=title or f"{audit.audit_code} Checklist v{version}",
            version=version,
        )
        seq = 0
        for tpl in templates:
            seq += 1
            AuditQuestion.objects.create(
                checklist=checklist,
                requirement=tpl.requirement,
                question=tpl.question,
                question_type=tpl.question_type,
                audit_objective=tpl.audit_objective,
                expected_evidence=tpl.expected_evidence,
                sequence=seq,
            )
        record_event(
            action="audits.checklist_generated",
            object_type="audits.AuditChecklist",
            object_id=checklist.id,
            actor=actor,
            after_state={"audit": audit.audit_code, "questions": seq},
        )
    return checklist
