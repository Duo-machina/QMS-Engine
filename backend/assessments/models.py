from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models.base import OrganizationOwnedModel, TimestampedModel


class ReadinessAssessment(OrganizationOwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"

    title = models.CharField(max_length=255)
    framework_edition = models.ForeignKey(
        "frameworks.FrameworkEdition",
        on_delete=models.PROTECT,
        related_name="readiness_assessments",
    )
    scope = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="readiness_assessments"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class AssessmentItem(TimestampedModel):
    class Result(models.TextChoices):
        MET = "met", "Met"
        PARTIAL = "partial", "Partially Met"
        GAP = "gap", "Gap Identified"
        NOT_APPLICABLE = "not_applicable", "Not Applicable"
        NOT_ASSESSED = "not_assessed", "Not Assessed"

    assessment = models.ForeignKey(
        ReadinessAssessment, on_delete=models.PROTECT, related_name="items"
    )
    requirement = models.ForeignKey(
        "frameworks.Requirement", on_delete=models.PROTECT, related_name="assessment_items"
    )
    result = models.CharField(max_length=20, choices=Result.choices, default=Result.NOT_ASSESSED)
    notes = models.TextField(blank=True)
    assessed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    assessed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "requirement"],
                name="unique_assessment_requirement_item",
            )
        ]
