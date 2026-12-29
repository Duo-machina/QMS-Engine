from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models.base import OrganizationOwnedModel, TimestampedModel


class RiskMethodology(OrganizationOwnedModel):
    class FrameworkArea(models.TextChoices):
        QUALITY = "quality", "Quality (QMS)"
        SECURITY = "security", "Information Security (ISMS)"
        ENVIRONMENTAL = "environmental", "Environmental (EMS)"

    name = models.CharField(max_length=150)
    framework_area = models.CharField(max_length=30, choices=FrameworkArea.choices)
    likelihood_max = models.PositiveSmallIntegerField(default=5)
    impact_max = models.PositiveSmallIntegerField(default=5)
    thresholds = models.JSONField(
        default=dict,
        help_text='e.g. {"low": 4, "medium": 9, "high": 15, "critical": 20}',
    )
    version = models.CharField(max_length=30, default="1.0")

    class Meta:
        verbose_name_plural = "risk methodologies"
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "framework_area", "version"],
                name="unique_risk_methodology_version",
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.framework_area} v{self.version})"


class Risk(OrganizationOwnedModel):
    class Category(models.TextChoices):
        QUALITY = "quality", "Quality"
        SECURITY = "security", "Information Security"
        ENVIRONMENTAL = "environmental", "Environmental"

    class Status(models.TextChoices):
        IDENTIFIED = "identified", "Identified"
        ASSESSED = "assessed", "Assessed"
        TREATMENT_PLANNED = "treatment_planned", "Treatment Planned"
        TREATMENT_IN_PROGRESS = "treatment_in_progress", "Treatment In Progress"
        MONITORING = "monitoring", "Monitoring"
        CLOSED = "closed", "Closed"

    code = models.CharField(max_length=40)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.QUALITY)
    process = models.ForeignKey(
        "processes.Process",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="risks",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_risks"
    )
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.IDENTIFIED, db_index=True
    )
    closure_rationale = models.TextField(blank=True)

    class Meta:
        ordering = ["code"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="unique_risk_code_per_org",
            )
        ]

    @property
    def latest_assessment(self):
        return self.assessments.order_by("-assessed_at").first()

    def __str__(self) -> str:
        return f"{self.code} — {self.title}"


class RiskAssessment(TimestampedModel):
    class AssessmentType(models.TextChoices):
        INHERENT = "inherent", "Inherent"
        RESIDUAL = "residual", "Residual"

    risk = models.ForeignKey(Risk, on_delete=models.PROTECT, related_name="assessments")
    methodology = models.ForeignKey(
        RiskMethodology, on_delete=models.PROTECT, related_name="assessments"
    )
    assessment_type = models.CharField(
        max_length=20, choices=AssessmentType.choices, default=AssessmentType.INHERENT
    )
    likelihood = models.PositiveSmallIntegerField()
    impact = models.PositiveSmallIntegerField()
    score = models.PositiveIntegerField(editable=False)
    assessed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="risk_assessments"
    )
    assessed_at = models.DateTimeField(default=timezone.now)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-assessed_at"]

    def save(self, *args, **kwargs):
        self.score = self.likelihood * self.impact
        super().save(*args, **kwargs)


class RiskTreatment(TimestampedModel):
    class TreatmentType(models.TextChoices):
        MITIGATE = "mitigate", "Mitigate"
        AVOID = "avoid", "Avoid"
        TRANSFER = "transfer", "Transfer"
        ACCEPT = "accept", "Accept"

    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"

    risk = models.ForeignKey(Risk, on_delete=models.PROTECT, related_name="treatments")
    treatment_type = models.CharField(
        max_length=20, choices=TreatmentType.choices, default=TreatmentType.MITIGATE
    )
    plan = models.TextField()
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="risk_treatments"
    )
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)


class RiskControl(TimestampedModel):
    risk = models.ForeignKey(Risk, on_delete=models.PROTECT, related_name="risk_controls")
    control = models.ForeignKey(
        "controls.Control", on_delete=models.PROTECT, related_name="risk_controls"
    )
    relationship_type = models.CharField(max_length=30, default="mitigates")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["risk", "control"],
                name="unique_risk_control_link",
            )
        ]


class Opportunity(OrganizationOwnedModel):
    class Status(models.TextChoices):
        IDENTIFIED = "identified", "Identified"
        EVALUATING = "evaluating", "Evaluating"
        IN_PROGRESS = "in_progress", "In Progress"
        REALIZED = "realized", "Realized"
        CLOSED = "closed", "Closed"

    code = models.CharField(max_length=40)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    expected_benefit = models.TextField(blank=True)
    category = models.CharField(
        max_length=30, choices=Risk.Category.choices, default=Risk.Category.QUALITY
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_opportunities"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IDENTIFIED)

    class Meta:
        verbose_name_plural = "opportunities"
        ordering = ["code"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="unique_opportunity_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.code} — {self.title}"


class OpportunityAction(TimestampedModel):
    opportunity = models.ForeignKey(Opportunity, on_delete=models.PROTECT, related_name="actions")
    action = models.TextField()
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="opportunity_actions"
    )
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, default="planned")
