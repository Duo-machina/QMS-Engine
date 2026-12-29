from django.conf import settings
from django.db import models

from core.models.base import OrganizationOwnedModel, TimestampedModel


class Process(OrganizationOwnedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        UNDER_REVIEW = "under_review", "Under Review"
        RETIRED = "retired", "Retired"

    code = models.CharField(max_length=40)
    name = models.CharField(max_length=200)
    department = models.ForeignKey(
        "organization.Department",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="processes",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_processes"
    )
    purpose = models.TextField(blank=True)
    inputs = models.TextField(blank=True)
    outputs = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["code"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="unique_process_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class ProcessVersion(TimestampedModel):
    process = models.ForeignKey(Process, on_delete=models.PROTECT, related_name="versions")
    version_number = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    effective_from = models.DateField(null=True, blank=True)
    approved_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="process_versions",
    )

    class Meta:
        ordering = ["process", "-version_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["process", "version_number"],
                name="unique_process_version_number",
            )
        ]


class ProcessInteraction(TimestampedModel):
    source_process = models.ForeignKey(
        Process, on_delete=models.PROTECT, related_name="outgoing_interactions"
    )
    target_process = models.ForeignKey(
        Process, on_delete=models.PROTECT, related_name="incoming_interactions"
    )
    interaction_type = models.CharField(max_length=60, default="handoff")
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.source_process.code} → {self.target_process.code}"
