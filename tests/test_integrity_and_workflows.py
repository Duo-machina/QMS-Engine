from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

import pytest
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from audits.models import (
    Audit,
    AuditAssignment,
    AuditCriteria,
    AuditFinding,
    AuditProgramme,
    AuditResponse,
)
from audits.services.execution import record_response, start_audit
from audits.services.independence import declare_independence
from audits.services.planning import approve_plan, ensure_scope, generate_checklist_from_criteria
from audits.services.review import (
    approve_and_issue_report,
    close_audit,
    generate_report_draft,
    submit_results,
    validate_findings,
)
from core.models import AuditEvent
from core.services import (
    IndependenceViolation,
    ResourceLockedError,
    SeparationOfDutiesViolation,
    record_event,
    verify_hash_chain,
)
from documents.models import Document
from documents.services.lifecycle import (
    approve_document,
    create_new_version,
    publish_document,
    submit_for_review,
)
from evidence.models import EvidenceRecord
from evidence.services.lifecycle import create_evidence_version_from_upload, review_evidence
from frameworks.models import Requirement
from frameworks.services.importer import import_framework_pack
from processes.models import Process
from risks.models import Risk, RiskMethodology
from risks.services.lifecycle import assess_risk, close_risk, plan_treatment


@pytest.mark.django_db
def test_audit_event_append_only_and_hash_chain(admin_user):
    ev1 = record_event(action="test.one", object_type="test", object_id="1", actor=admin_user)
    record_event(action="test.two", object_type="test", object_id="2", actor=admin_user)

    with pytest.raises(PermissionDenied):
        ev1.action = "tampered"
        ev1.save()

    with pytest.raises(PermissionDenied):
        ev1.delete()

    with pytest.raises(PermissionDenied):
        AuditEvent.objects.all().update(action="tampered")

    with pytest.raises(PermissionDenied):
        AuditEvent.objects.all().delete()

    valid, errors = verify_hash_chain()
    assert valid is True
    assert errors == []


@pytest.mark.django_db
def test_document_lifecycle_and_separation_of_duties(org, process_owner, doc_controller):
    doc = Document.objects.create(
        organization=org,
        document_code="POL-001",
        title="Quality Policy",
        owner=process_owner,
    )
    create_new_version(document=doc, actor=process_owner, change_summary="Initial")
    submit_for_review(document=doc, actor=process_owner)

    # Owner/author cannot self-approve without override justification
    with pytest.raises(SeparationOfDutiesViolation):
        approve_document(document=doc, actor=process_owner)

    approve_document(document=doc, actor=doc_controller, comments="Looks good")
    assert doc.current_version.is_locked is True
    publish_document(document=doc, actor=doc_controller)
    assert doc.status == Document.Status.PUBLISHED

    # Creating a new revision spawns v2 and preserves locked v1
    v2 = create_new_version(document=doc, actor=process_owner, change_summary="Annual update")
    assert v2.version_number == 2
    assert doc.status == Document.Status.DRAFT
    assert doc.versions.get(version_number=1).is_locked is True


@pytest.mark.django_db
def test_evidence_upload_integrity_and_review(org, process_owner, doc_controller):
    rec = EvidenceRecord.objects.create(
        organization=org, title="Test Evidence", owner=process_owner
    )
    payload = BytesIO(b"hello qms evidence")
    v1 = create_evidence_version_from_upload(
        evidence=rec,
        file_obj=payload,
        actor=process_owner,
        filename="evidence.txt",
        mime_type="text/plain",
    )
    assert len(v1.checksum_sha256) == 64
    assert v1.size_bytes == len(b"hello qms evidence")

    review_evidence(evidence=rec, actor=doc_controller, decision="accepted", comments="Verified")
    assert rec.status == EvidenceRecord.Status.ACCEPTED


@pytest.mark.django_db
def test_risk_lifecycle_with_configurable_methodology(org, process_owner):
    methodology = RiskMethodology.objects.create(
        organization=org,
        name="QMS 5x5",
        framework_area=RiskMethodology.FrameworkArea.QUALITY,
        likelihood_max=5,
        impact_max=5,
        thresholds={"low": 4, "medium": 9, "high": 15},
    )
    risk = Risk.objects.create(
        organization=org,
        code="RSK-001",
        title="Release defect risk",
        owner=process_owner,
    )
    a = assess_risk(risk=risk, methodology=methodology, likelihood=3, impact=4, actor=process_owner)
    assert a.score == 12
    assert risk.status == Risk.Status.ASSESSED

    plan_treatment(
        risk=risk,
        treatment_type="mitigate",
        plan="Add automated regression suite",
        owner=process_owner,
        actor=process_owner,
    )
    assert risk.status == Risk.Status.TREATMENT_PLANNED

    close_risk(risk=risk, actor=process_owner, rationale="Mitigated and monitored for 2 quarters")
    assert risk.status == Risk.Status.CLOSED


@pytest.mark.django_db
def test_end_to_end_internal_audit_lifecycle(org, admin_user, lead_auditor, process_owner):
    import_framework_pack(
        Path(settings.REPO_ROOT) / "framework_packs/iso-9001-2026/pack.yaml",
        install=True,
        actor=admin_user,
        organization=org,
    )
    req = Requirement.objects.filter(requirement_code="4.1").first()
    proc = Process.objects.create(
        organization=org, code="PROC-ENG", name="Engineering", owner=process_owner
    )

    prog = AuditProgramme.objects.create(
        organization=org,
        name="2027 Programme",
        period_start=date(2027, 1, 1),
        period_end=date(2027, 12, 31),
        owner=admin_user,
    )
    audit = Audit.objects.create(
        organization=org,
        programme=prog,
        audit_code="AUD-2027-001",
        title="Internal QMS Audit",
        lead_auditor=lead_auditor,
        planned_start=timezone.now(),
        planned_end=timezone.now() + timedelta(days=2),
    )
    scope = ensure_scope(audit)
    scope.processes.add(proc)
    AuditCriteria.objects.create(audit=audit, requirement=req)

    approve_plan(audit=audit, actor=admin_user)
    assert audit.status == Audit.Status.PLANNED

    # Cannot start without independence declaration
    with pytest.raises(IndependenceViolation):
        start_audit(audit=audit, actor=lead_auditor)

    lead_assignment = AuditAssignment.objects.get(audit=audit, user=lead_auditor)
    declare_independence(assignment=lead_assignment, no_conflict_confirmed=True, actor=lead_auditor)

    checklist = generate_checklist_from_criteria(audit=audit, actor=lead_auditor)
    assert checklist.questions.count() >= 1

    start_audit(audit=audit, actor=lead_auditor)
    assert audit.status == Audit.Status.IN_PROGRESS

    q = checklist.questions.first()
    record_response(
        audit=audit,
        question=q,
        result=AuditResponse.Result.PARTIALLY_CONFORMING,
        response_notes="Review records incomplete",
        auditor=lead_auditor,
    )

    finding = AuditFinding.objects.create(
        organization=org,
        audit=audit,
        finding_code="FND-001",
        requirement=req,
        classification=AuditFinding.Classification.MINOR_NC,
        title="Incomplete context review",
        description="Context register not updated in last 12 months.",
        owner=process_owner,
    )

    submit_results(audit=audit, actor=lead_auditor)
    validate_findings(audit=audit, actor=lead_auditor)
    finding.refresh_from_db()
    assert finding.status == AuditFinding.Status.VALIDATED

    report = generate_report_draft(
        audit=audit, actor=lead_auditor, executive_summary="Summary", conclusion="Minor NC"
    )
    approve_and_issue_report(audit=audit, actor=lead_auditor)
    report.refresh_from_db()
    assert report.is_immutable is True

    # Issued report must be immutable
    with pytest.raises(ResourceLockedError):
        report.executive_summary = "Tampered"
        report.save()

    # Closing audit must NOT close validated findings
    close_audit(audit=audit, actor=admin_user)
    assert audit.status == Audit.Status.CLOSED
    finding.refresh_from_db()
    assert finding.status == AuditFinding.Status.VALIDATED
