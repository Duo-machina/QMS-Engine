from django.conf import settings
from django.db import models

from core.models.base import OrganizationOwnedModel, TimestampedModel


class Document(OrganizationOwnedModel):
    class DocumentType(models.TextChoices):
        POLICY = "policy", "Policy"
        PROCEDURE = "procedure", "Procedure"
        WORK_INSTRUCTION = "work_instruction", "Work Instruction"
        FORM = "form", "Form / Template"
        MANUAL = "manual", "Management System Manual"
        SCOPE = "scope", "Scope Statement"
        SOA = "soa", "Statement of Applicability"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        INTERNAL_REVIEW = "internal_review", "Internal Review"
        APPROVED = "approved", "Approved"
        PUBLISHED = "published", "Published"
        SUPERSEDED = "superseded", "Superseded"
        WITHDRAWN = "withdrawn", "Withdrawn"
        ARCHIVED = "archived", "Archived"

    document_code = models.CharField(max_length=60)
    title = models.CharField(max_length=255)
    document_type = models.CharField(
        max_length=40, choices=DocumentType.choices, default=DocumentType.PROCEDURE
    )
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_documents"
    )
    current_version = models.ForeignKey(
        "DocumentVersion",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.DRAFT, db_index=True
    )

    class Meta:
        ordering = ["document_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "document_code"],
                name="unique_document_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.document_code} — {self.title}"


class DocumentVersion(TimestampedModel):
    document = models.ForeignKey(Document, on_delete=models.PROTECT, related_name="versions")
    version_number = models.PositiveIntegerField()
    storage_key = models.CharField(max_length=500, blank=True)
    checksum_sha256 = models.CharField(max_length=64, blank=True)
    mime_type = models.CharField(max_length=120, blank=True)
    size_bytes = models.PositiveBigIntegerField(default=0)
    original_filename = models.CharField(max_length=255, blank=True)
    change_summary = models.TextField(blank=True)
    is_locked = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_document_versions"
    )

    class Meta:
        ordering = ["document", "-version_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["document", "version_number"],
                name="unique_document_version_number",
            )
        ]

    def __str__(self) -> str:
        return f"{self.document.document_code} v{self.version_number}"


class DocumentApproval(TimestampedModel):
    class Decision(models.TextChoices):
        APPROVED = "approved", "Approved"
        RETURNED = "returned", "Returned for Revision"

    document_version = models.ForeignKey(
        DocumentVersion, on_delete=models.PROTECT, related_name="approvals"
    )
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="document_approvals"
    )
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comments = models.TextField(blank=True)
    override_reason = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
