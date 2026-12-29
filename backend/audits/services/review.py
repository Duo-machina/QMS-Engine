from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from audits.models import Audit, AuditFinding, AuditReport
from core.services import InvalidStateTransition, PermissionDeniedError, record_event


def submit_results(*, audit: Audit, actor) -> Audit:
    if audit.status != Audit.Status.IN_PROGRESS:
        raise InvalidStateTransition(
            "Audit must be in progress to submit results for findings review.",
            details={"current_state": audit.status, "requested_action": "submit_results"},
        )
    with transaction.atomic():
        before = {"status": audit.status}
        audit.status = Audit.Status.FINDINGS_REVIEW
        audit.save(update_fields=["status", "updated_at"])
        record_event(
            action="audits.results_submitted",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            before_state=before,
            after_state={"status": audit.status},
        )
    return audit


def validate_findings(*, audit: Audit, actor) -> Audit:
    if audit.status != Audit.Status.FINDINGS_REVIEW:
        raise InvalidStateTransition(
            "Audit must be in findings review before validating findings.",
            details={"current_state": audit.status, "requested_action": "validate_findings"},
        )
    with transaction.atomic():
        before = {"status": audit.status}
        audit.findings.filter(
            status__in=[AuditFinding.Status.DRAFT, AuditFinding.Status.SUBMITTED]
        ).update(status=AuditFinding.Status.VALIDATED)
        audit.status = Audit.Status.REPORT_DRAFT
        audit.save(update_fields=["status", "updated_at"])
        record_event(
            action="audits.findings_validated",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            before_state=before,
            after_state={"status": audit.status},
        )
    return audit


def generate_report_draft(
    *, audit: Audit, actor, executive_summary: str = "", conclusion: str = ""
) -> AuditReport:
    if audit.status not in {Audit.Status.REPORT_DRAFT, Audit.Status.REPORT_REVIEW}:
        raise InvalidStateTransition(
            "Audit must be in report draft stage to create a report draft.",
            details={"current_state": audit.status, "requested_action": "generate_report"},
        )
    with transaction.atomic():
        last = audit.reports.order_by("-version").first()
        version = (last.version + 1) if last else 1
        report = AuditReport.objects.create(
            audit=audit,
            version=version,
            executive_summary=executive_summary,
            conclusion=conclusion,
            status=AuditReport.Status.IN_REVIEW,
        )
        audit.status = Audit.Status.REPORT_REVIEW
        audit.save(update_fields=["status", "updated_at"])
        record_event(
            action="audits.report_submitted_for_review",
            object_type="audits.AuditReport",
            object_id=report.id,
            actor=actor,
            after_state={"audit": audit.audit_code, "report_version": version},
        )
    return report


def approve_and_issue_report(*, audit: Audit, actor) -> AuditReport:
    if audit.status != Audit.Status.REPORT_REVIEW:
        raise InvalidStateTransition(
            "An audit cannot be issued before report approval in report review.",
            details={"current_state": audit.status, "requested_action": "approve_report"},
        )
    if actor.id != audit.lead_auditor_id and not actor.is_superuser:
        raise PermissionDeniedError(
            "Only the assigned Lead Auditor may approve and issue the audit report."
        )

    report = audit.reports.order_by("-version").first()
    if report is None:
        raise InvalidStateTransition("No report draft exists to issue.")

    with transaction.atomic():
        before = {"status": audit.status}
        report.status = AuditReport.Status.ISSUED
        report.approved_by = actor
        report.approved_at = timezone.now()
        report.is_immutable = True
        report.save(
            update_fields=["status", "approved_by", "approved_at", "is_immutable", "updated_at"]
        )
        audit.status = Audit.Status.ISSUED
        audit.actual_end = timezone.now()
        audit.save(update_fields=["status", "actual_end", "updated_at"])
        record_event(
            action="audits.report_issued",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            before_state=before,
            after_state={"status": audit.status, "report_version": report.version},
        )
    return report


def close_audit(*, audit: Audit, actor) -> Audit:
    """Close audit administration without closing its open findings."""
    if audit.status != Audit.Status.ISSUED:
        raise InvalidStateTransition(
            "Only issued audits can be closed.",
            details={"current_state": audit.status, "requested_action": "close"},
        )
    with transaction.atomic():
        before = {"status": audit.status}
        audit.status = Audit.Status.CLOSED
        audit.save(update_fields=["status", "updated_at"])
        record_event(
            action="audits.closed",
            object_type="audits.Audit",
            object_id=audit.id,
            actor=actor,
            before_state=before,
            after_state={
                "status": audit.status,
                "open_findings_retained": audit.findings.count(),
            },
        )
    return audit
