from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from audits.models import (
    Audit,
    AuditEvidenceLink,
    AuditObservation,
    AuditQuestion,
    AuditResponse,
)
from audits.services.independence import check_audit_independence
from core.services import InvalidStateTransition, record_event
from evidence.models import EvidenceVersion


def start_audit(*, audit: Audit, actor) -> Audit:
    if audit.status not in {Audit.Status.PLANNED, Audit.Status.IN_PREPARATION}:
        raise InvalidStateTransition(
            "Audit must be planned or in preparation before starting.",
            details={"current_state": audit.status, "requested_action": "start"},
        )
    check_audit_independence(audit)

    with transaction.atomic():
        before = {"status": audit.status}
        audit.status = Audit.Status.IN_PROGRESS
        audit.actual_start = timezone.now()
        audit.save(update_fields=["status", "actual_start", "updated_at"])
        record_event(
            action="audits.started",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            before_state=before,
            after_state={"status": audit.status},
        )
    return audit


def record_response(
    *,
    audit: Audit,
    question: AuditQuestion,
    result: str,
    response_notes: str,
    auditor,
    evidence_version_ids: list | None = None,
) -> AuditResponse:
    if audit.status != Audit.Status.IN_PROGRESS:
        raise InvalidStateTransition(
            "Responses can only be recorded while an audit is in progress.",
            details={"current_state": audit.status, "requested_action": "record_response"},
        )
    with transaction.atomic():
        response = AuditResponse.objects.create(
            question=question,
            result=result,
            response_notes=response_notes,
            auditor=auditor,
        )
        for ev_id in evidence_version_ids or []:
            ev = EvidenceVersion.objects.get(pk=ev_id)
            AuditEvidenceLink.objects.create(
                audit=audit,
                response=response,
                evidence_version=ev,
                linked_by=auditor,
            )
        record_event(
            action="audits.response_recorded",
            object_type="audits.AuditResponse",
            object_id=response.id,
            actor=auditor,
            after_state={"audit": audit.audit_code, "result": result},
        )
    return response


def record_observation(
    *,
    audit: Audit,
    description: str,
    classification: str,
    actor,
    evidence_reference: str = "",
    process=None,
) -> AuditObservation:
    with transaction.atomic():
        obs = AuditObservation.objects.create(
            audit=audit,
            description=description,
            classification=classification,
            evidence_reference=evidence_reference,
            process=process,
            recorded_by=actor,
        )
        record_event(
            action="audits.observation_recorded",
            object_type="audits.AuditObservation",
            object_id=obs.id,
            actor=actor,
            after_state={"audit": audit.audit_code, "classification": classification},
        )
    return obs
