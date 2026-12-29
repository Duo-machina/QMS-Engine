from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models.base import OrganizationOwnedModel, TimestampedModel


class Control(OrganizationOwnedModel):
    class ControlType(models.TextChoices):
        PREVENTIVE = "preventive", "Preventive"
        DETECTIVE = "detective", "Detective"
        CORRECTIVE = "corrective", "Corrective"
        DIRECTIVE = "directive", "Directive"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        DRAFT = "draft", "Draft"
        RETIRED = "retired", "Retired"

    code = models.CharField(max_length=60)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    control_type = models.CharField(
        max_length=20, choices=ControlType.choices, default=ControlType.PREVENTIVE
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_controls"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["code"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="unique_control_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class RequirementControlMap(TimestampedModel):
    class MappingStrength(models.TextChoices):
        PRIMARY = "primary", "Primary"
        SUPPORTING = "supporting", "Supporting"
        COMPENSATING = "compensating", "Compensating"

    requirement = models.ForeignKey(
        "frameworks.Requirement", on_delete=models.PROTECT, related_name="control_mappings"
    )
    control = models.ForeignKey(
        Control, on_delete=models.PROTECT, related_name="requirement_mappings"
    )
    mapping_strength = models.CharField(
        max_length=20, choices=MappingStrength.choices, default=MappingStrength.PRIMARY
    )
    rationale = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["requirement", "control"],
                name="unique_requirement_control_map",
            )
        ]


class ProcessControlMap(TimestampedModel):
    process = models.ForeignKey(
        "processes.Process", on_delete=models.PROTECT, related_name="control_mappings"
    )
    control = models.ForeignKey(Control, on_delete=models.PROTECT, related_name="process_mappings")
    implementation_notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["process", "control"],
                name="unique_process_control_map",
            )
        ]


class ControlAssessment(TimestampedModel):
    class Result(models.TextChoices):
        EFFECTIVE = "effective", "Effective"
        PARTIALLY_EFFECTIVE = "partially_effective", "Partially Effective"
        INEFFECTIVE = "ineffective", "Ineffective"
        NOT_TESTED = "not_tested", "Not Tested"

    control = models.ForeignKey(Control, on_delete=models.PROTECT, related_name="assessments")
    assessor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="control_assessments"
    )
    result = models.CharField(max_length=30, choices=Result.choices)
    assessed_at = models.DateTimeField(default=timezone.now)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-assessed_at"]
