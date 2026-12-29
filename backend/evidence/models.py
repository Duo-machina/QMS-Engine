from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models.base import OrganizationOwnedModel, TimestampedModel


class EvidenceRecord(OrganizationOwnedModel):
    class SourceType(models.TextChoices):
        MANUAL_UPLOAD = "manual_upload", "Manual Upload"
        SYSTEM_RECORD = "system_record", "System Record"
        APPROVED_DOCUMENT = "approved_document", "Approved Document"
        INTERVIEW_NOTE = "interview_note", "Interview Note"
        OPERATIONAL_RECORD = "operational_record", "Operational Record"
        IMPORT = "import", "Structured Import"

    class Classification(models.TextChoices):
        INTERNAL = "internal", "Internal"
        CONFIDENTIAL = "confidential", "Confidential"
        RESTRICTED = "restricted", "Restricted"

    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        EXPIRED = "expired", "Expired"
        SUPERSEDED = "superseded", "Superseded"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    source_type = models.CharField(
        max_length=30, choices=SourceType.choices, default=SourceType.MANUAL_UPLOAD
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_evidence"
    )
    classification = models.CharField(
        max_length=20, choices=Classification.choices, default=Classification.INTERNAL
    )
    expiry_date = models.DateField(null=True, blank=True, db_index=True)
    current_version = models.ForeignKey(
        "EvidenceVersion",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SUBMITTED, db_index=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class EvidenceVersion(TimestampedModel):
    evidence = models.ForeignKey(EvidenceRecord, on_delete=models.PROTECT, related_name="versions")
    version_number = models.PositiveIntegerField()
    storage_key = models.CharField(max_length=500)
    checksum_sha256 = models.CharField(max_length=64, db_index=True)
    mime_type = models.CharField(max_length=120)
    size_bytes = models.PositiveBigIntegerField()
    original_filename = models.CharField(max_length=255)
    collected_at = models.DateTimeField(default=timezone.now)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="uploaded_evidence_versions",
    )

    class Meta:
        ordering = ["evidence", "-version_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["evidence", "version_number"],
                name="unique_evidence_version_number",
            )
        ]

    def __str__(self) -> str:
        return f"{self.evidence.title} v{self.version_number}"


class EvidenceReview(TimestampedModel):
    class Decision(models.TextChoices):
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    evidence_version = models.ForeignKey(
        EvidenceVersion, on_delete=models.PROTECT, related_name="reviews"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="evidence_reviews"
    )
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comments = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]


class EvidenceAccessLog(models.Model):
    evidence_version = models.ForeignKey(
        EvidenceVersion, on_delete=models.PROTECT, related_name="access_logs"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="evidence_access_logs"
    )
    action = models.CharField(max_length=40, default="download")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    request_metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return f"{self.action} on {self.evidence_version_id} by {self.user_id}"


class RequirementEvidenceLink(TimestampedModel):
    evidence_version = models.ForeignKey(
        EvidenceVersion, on_delete=models.PROTECT, related_name="requirement_links"
    )
    requirement = models.ForeignKey(
        "frameworks.Requirement", on_delete=models.PROTECT, related_name="evidence_links"
    )
    relationship_type = models.CharField(max_length=40, default="supports")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["evidence_version", "requirement"],
                name="unique_evidence_requirement_link",
            )
        ]


class ControlEvidenceLink(TimestampedModel):
    evidence_version = models.ForeignKey(
        EvidenceVersion, on_delete=models.PROTECT, related_name="control_links"
    )
    control = models.ForeignKey(
        "controls.Control", on_delete=models.PROTECT, related_name="evidence_links"
    )
    relationship_type = models.CharField(max_length=40, default="supports")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["evidence_version", "control"],
                name="unique_evidence_control_link",
            )
        ]


class RiskEvidenceLink(TimestampedModel):
    evidence_version = models.ForeignKey(
        EvidenceVersion, on_delete=models.PROTECT, related_name="risk_links"
    )
    risk = models.ForeignKey("risks.Risk", on_delete=models.PROTECT, related_name="evidence_links")
    relationship_type = models.CharField(max_length=40, default="supports")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["evidence_version", "risk"],
                name="unique_evidence_risk_link",
            )
        ]
