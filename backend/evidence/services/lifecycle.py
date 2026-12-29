from __future__ import annotations

from django.db import transaction

from core.services import InvalidStateTransition, record_event
from core.storage import save_uploaded_file, verify_stored_object
from evidence.models import EvidenceAccessLog, EvidenceRecord, EvidenceReview, EvidenceVersion


def create_evidence_version_from_upload(
    *,
    evidence: EvidenceRecord,
    file_obj,
    actor,
    filename: str = "",
    mime_type: str = "",
) -> EvidenceVersion:
    """Server-mediated upload to MinIO/storage with SHA-256 checksum & versioning."""
    meta = save_uploaded_file(
        f"evidence/{evidence.id}",
        file_obj,
        filename or file_obj.name,
        mime_type,
    )
    return _persist_version(evidence=evidence, meta=meta, actor=actor)


def confirm_stored_evidence_version(
    *,
    evidence: EvidenceRecord,
    storage_key: str,
    actor,
) -> EvidenceVersion:
    """Two-step API confirmation: verify object exists, hash it, validate MIME/size."""
    meta = verify_stored_object(storage_key)
    return _persist_version(evidence=evidence, meta=meta, actor=actor)


def _persist_version(*, evidence: EvidenceRecord, meta: dict, actor) -> EvidenceVersion:
    with transaction.atomic():
        last = evidence.versions.order_by("-version_number").first()
        next_num = (last.version_number + 1) if last else 1
        version = EvidenceVersion.objects.create(
            evidence=evidence,
            version_number=next_num,
            uploaded_by=actor,
            **meta,
        )
        evidence.current_version = version
        if evidence.status in {EvidenceRecord.Status.REJECTED, EvidenceRecord.Status.EXPIRED}:
            evidence.status = EvidenceRecord.Status.SUBMITTED
        evidence.save(update_fields=["current_version", "status", "updated_at"])
        record_event(
            action="evidence.version_created",
            object_type="evidence.EvidenceVersion",
            object_id=version.id,
            actor=actor,
            after_state={
                "evidence_id": str(evidence.id),
                "version": next_num,
                "checksum_sha256": version.checksum_sha256,
                "size_bytes": version.size_bytes,
            },
        )
        return version


def start_evidence_review(*, evidence: EvidenceRecord, actor) -> EvidenceRecord:
    if evidence.status not in {EvidenceRecord.Status.SUBMITTED, EvidenceRecord.Status.EXPIRED}:
        raise InvalidStateTransition(
            "Evidence must be submitted or expired to start review.",
            details={"current_state": evidence.status, "requested_action": "start_review"},
        )
    with transaction.atomic():
        before = {"status": evidence.status}
        evidence.status = EvidenceRecord.Status.UNDER_REVIEW
        evidence.save(update_fields=["status", "updated_at"])
        record_event(
            action="evidence.review_started",
            object_type="evidence.EvidenceRecord",
            object_id=evidence.id,
            actor=actor,
            before_state=before,
            after_state={"status": evidence.status},
        )
    return evidence


def review_evidence(
    *,
    evidence: EvidenceRecord,
    actor,
    decision: str,
    comments: str = "",
) -> EvidenceRecord:
    if evidence.status not in {EvidenceRecord.Status.SUBMITTED, EvidenceRecord.Status.UNDER_REVIEW}:
        raise InvalidStateTransition(
            "Evidence must be submitted or under review before recording a decision.",
            details={"current_state": evidence.status, "requested_action": "review"},
        )
    if evidence.current_version is None:
        raise InvalidStateTransition("Evidence has no uploaded version to review.")
    if decision not in {EvidenceReview.Decision.ACCEPTED, EvidenceReview.Decision.REJECTED}:
        raise InvalidStateTransition(f"Invalid review decision '{decision}'.")

    with transaction.atomic():
        before = {"status": evidence.status}
        EvidenceReview.objects.create(
            evidence_version=evidence.current_version,
            reviewer=actor,
            decision=decision,
            comments=comments,
        )
        evidence.status = (
            EvidenceRecord.Status.ACCEPTED
            if decision == EvidenceReview.Decision.ACCEPTED
            else EvidenceRecord.Status.REJECTED
        )
        evidence.save(update_fields=["status", "updated_at"])
        record_event(
            action=f"evidence.{decision}",
            object_type="evidence.EvidenceRecord",
            object_id=evidence.id,
            actor=actor,
            reason=comments,
            before_state=before,
            after_state={
                "status": evidence.status,
                "version": evidence.current_version.version_number,
            },
        )
    return evidence


def log_evidence_access(
    *, version: EvidenceVersion, user, action: str = "download", metadata: dict | None = None
) -> EvidenceAccessLog:
    entry = EvidenceAccessLog.objects.create(
        evidence_version=version,
        user=user,
        action=action,
        request_metadata=metadata or {},
    )
    record_event(
        action=f"evidence.{action}",
        object_type="evidence.EvidenceVersion",
        object_id=version.id,
        actor=user,
        after_state={"checksum_sha256": version.checksum_sha256},
    )
    return entry
