from __future__ import annotations

from django.db import transaction

from core.services import (
    InvalidStateTransition,
    SeparationOfDutiesViolation,
    record_event,
)
from core.storage import save_uploaded_file
from documents.models import Document, DocumentApproval, DocumentVersion


def create_new_version(
    *,
    document: Document,
    actor,
    change_summary: str = "",
    file_obj=None,
    filename: str = "",
    mime_type: str = "",
) -> DocumentVersion:
    """Create a new immutable version record; never overwrites prior approved versions."""
    with transaction.atomic():
        last = document.versions.order_by("-version_number").first()
        next_num = (last.version_number + 1) if last else 1
        meta = {
            "storage_key": "",
            "checksum_sha256": "",
            "mime_type": "",
            "size_bytes": 0,
            "original_filename": "",
        }
        if file_obj is not None:
            meta = save_uploaded_file(
                f"documents/{document.id}", file_obj, filename or file_obj.name, mime_type
            )

        version = DocumentVersion.objects.create(
            document=document,
            version_number=next_num,
            change_summary=change_summary,
            created_by=actor,
            **meta,
        )
        document.current_version = version
        if document.status in {
            Document.Status.PUBLISHED,
            Document.Status.APPROVED,
            Document.Status.SUPERSEDED,
        }:
            document.status = Document.Status.DRAFT
        document.save(update_fields=["current_version", "status", "updated_at"])

        record_event(
            action="documents.version_created",
            object_type="documents.DocumentVersion",
            object_id=version.id,
            actor=actor,
            after_state={
                "document": document.document_code,
                "version": next_num,
                "checksum": meta["checksum_sha256"],
            },
        )
        return version


def submit_for_review(*, document: Document, actor) -> Document:
    if document.status != Document.Status.DRAFT:
        raise InvalidStateTransition(
            "Only draft documents can be submitted for review.",
            details={"current_state": document.status, "requested_action": "submit_for_review"},
        )
    if document.current_version is None:
        raise InvalidStateTransition("Cannot submit a document without a version.")

    with transaction.atomic():
        before = {"status": document.status}
        document.status = Document.Status.INTERNAL_REVIEW
        document.save(update_fields=["status", "updated_at"])
        record_event(
            action="documents.submitted_for_review",
            object_type="documents.Document",
            object_id=document.id,
            actor=actor,
            before_state=before,
            after_state={
                "status": document.status,
                "version": document.current_version.version_number,
            },
        )
    return document


def approve_document(
    *,
    document: Document,
    actor,
    comments: str = "",
    override_reason: str = "",
) -> Document:
    if document.status != Document.Status.INTERNAL_REVIEW:
        raise InvalidStateTransition(
            "Document must be in internal review before approval.",
            details={"current_state": document.status, "requested_action": "approve"},
        )
    version = document.current_version
    if version is None:
        raise InvalidStateTransition("No current version to approve.")

    if (
        version.created_by_id == actor.id or document.owner_id == actor.id
    ) and not override_reason.strip():
        raise SeparationOfDutiesViolation(
            "Document authors/owners cannot approve their own version "
            "without a documented override reason.",
            details={"document_code": document.document_code, "version": version.version_number},
        )

    with transaction.atomic():
        before = {"status": document.status}
        DocumentApproval.objects.create(
            document_version=version,
            approver=actor,
            decision=DocumentApproval.Decision.APPROVED,
            comments=comments,
            override_reason=override_reason,
        )
        version.is_locked = True
        version.save(update_fields=["is_locked", "updated_at"])
        document.status = Document.Status.APPROVED
        document.save(update_fields=["status", "updated_at"])
        record_event(
            action="documents.approved",
            object_type="documents.Document",
            object_id=document.id,
            actor=actor,
            reason=override_reason or comments,
            before_state=before,
            after_state={"status": document.status, "version": version.version_number},
        )
    return document


def return_for_revision(*, document: Document, actor, comments: str = "") -> Document:
    if document.status != Document.Status.INTERNAL_REVIEW:
        raise InvalidStateTransition(
            "Only documents in internal review can be returned for revision.",
            details={"current_state": document.status, "requested_action": "return"},
        )
    with transaction.atomic():
        before = {"status": document.status}
        if document.current_version:
            DocumentApproval.objects.create(
                document_version=document.current_version,
                approver=actor,
                decision=DocumentApproval.Decision.RETURNED,
                comments=comments,
            )
        document.status = Document.Status.DRAFT
        document.save(update_fields=["status", "updated_at"])
        record_event(
            action="documents.returned",
            object_type="documents.Document",
            object_id=document.id,
            actor=actor,
            reason=comments,
            before_state=before,
            after_state={"status": document.status},
        )
    return document


def publish_document(*, document: Document, actor) -> Document:
    if document.status != Document.Status.APPROVED:
        raise InvalidStateTransition(
            "Only approved documents can be published.",
            details={"current_state": document.status, "requested_action": "publish"},
        )
    with transaction.atomic():
        before = {"status": document.status}
        document.status = Document.Status.PUBLISHED
        document.save(update_fields=["status", "updated_at"])
        if document.current_version and not document.current_version.is_locked:
            document.current_version.is_locked = True
            document.current_version.save(update_fields=["is_locked", "updated_at"])
        record_event(
            action="documents.published",
            object_type="documents.Document",
            object_id=document.id,
            actor=actor,
            before_state=before,
            after_state={"status": document.status},
        )
    return document


def withdraw_document(*, document: Document, actor, reason: str = "") -> Document:
    if document.status != Document.Status.PUBLISHED:
        raise InvalidStateTransition(
            "Only published documents can be withdrawn.",
            details={"current_state": document.status, "requested_action": "withdraw"},
        )
    with transaction.atomic():
        before = {"status": document.status}
        document.status = Document.Status.WITHDRAWN
        document.save(update_fields=["status", "updated_at"])
        record_event(
            action="documents.withdrawn",
            object_type="documents.Document",
            object_id=document.id,
            actor=actor,
            reason=reason,
            before_state=before,
            after_state={"status": document.status},
        )
    return document
