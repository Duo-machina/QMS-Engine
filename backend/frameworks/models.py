from django.conf import settings
from django.db import models

from core.models.base import TimestampedModel
from core.services.exceptions import ResourceLockedError


class Framework(TimestampedModel):
    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=255)
    publisher = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class FrameworkEdition(TimestampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        SUPERSEDED = "superseded", "Superseded"
        RETIRED = "retired", "Retired"

    framework = models.ForeignKey(Framework, on_delete=models.PROTECT, related_name="editions")
    edition = models.CharField(max_length=40)
    pack_version = models.CharField(max_length=40, default="1.0.0")
    language = models.CharField(max_length=10, default="en")
    published_on = models.DateField(null=True, blank=True)
    amendment_metadata = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PUBLISHED)
    is_immutable = models.BooleanField(default=False)

    class Meta:
        ordering = ["framework__code", "-edition"]
        constraints = [
            models.UniqueConstraint(
                fields=["framework", "edition"],
                name="unique_framework_edition",
            )
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            prev = FrameworkEdition.objects.filter(pk=self.pk).values("is_immutable").first()
            if prev and prev["is_immutable"] and self.status == self.Status.DRAFT:
                raise ResourceLockedError("Published framework editions cannot revert to draft.")
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.framework.name} ({self.edition})"


class FrameworkInstallation(TimestampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        RETIRED = "retired", "Retired"

    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.PROTECT,
        related_name="framework_installations",
    )
    framework_edition = models.ForeignKey(
        FrameworkEdition,
        on_delete=models.PROTECT,
        related_name="installations",
    )
    adopted_on = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "framework_edition"],
                name="unique_org_framework_installation",
            )
        ]

    def __str__(self) -> str:
        return f"{self.organization.name} → {self.framework_edition}"


class Clause(TimestampedModel):
    edition = models.ForeignKey(FrameworkEdition, on_delete=models.PROTECT, related_name="clauses")
    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
    )
    clause_number = models.CharField(max_length=40)
    title = models.CharField(max_length=255)
    sequence = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["edition", "sequence", "clause_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["edition", "clause_number"],
                name="unique_clause_number_per_edition",
            )
        ]

    def __str__(self) -> str:
        return f"{self.clause_number} {self.title}"


class Requirement(TimestampedModel):
    class RequirementType(models.TextChoices):
        REQUIREMENT = "requirement", "Requirement"
        GUIDANCE = "guidance", "Guidance"
        INFORMATIVE = "informative", "Informative"
        ORGANIZATIONAL_INTERPRETATION = (
            "organizational_interpretation",
            "Organizational Interpretation",
        )

    clause = models.ForeignKey(Clause, on_delete=models.PROTECT, related_name="requirements")
    edition = models.ForeignKey(
        FrameworkEdition, on_delete=models.PROTECT, related_name="requirements"
    )
    requirement_code = models.CharField(max_length=60)
    title = models.CharField(max_length=255)
    interpretation = models.TextField(
        blank=True,
        help_text="Original implementation guidance (not copyrighted standard text).",
    )
    requirement_type = models.CharField(
        max_length=40,
        choices=RequirementType.choices,
        default=RequirementType.REQUIREMENT,
    )

    class Meta:
        ordering = ["edition", "requirement_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["edition", "requirement_code"],
                name="unique_requirement_code_per_edition",
            )
        ]

    def __str__(self) -> str:
        return f"{self.requirement_code} — {self.title}"


class GuidanceReference(TimestampedModel):
    requirement = models.ForeignKey(
        Requirement, on_delete=models.PROTECT, related_name="guidance_references"
    )
    reference_type = models.CharField(max_length=60, default="implementation_note")
    content = models.TextField()
    source_reference = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:
        return f"{self.requirement.requirement_code} ({self.reference_type})"


class AuditQuestionTemplate(TimestampedModel):
    class QuestionType(models.TextChoices):
        REQUIREMENT_VERIFICATION = "requirement_verification", "Requirement Verification"
        PROCESS_EFFECTIVENESS = "process_effectiveness", "Process Effectiveness"
        DOCUMENT_REVIEW = "document_review", "Document Review"
        INTERVIEW = "interview", "Personnel Interview"
        SAMPLING = "sampling", "Record Sampling"
        OBSERVATION = "observation", "Observation"
        MEASUREMENT = "measurement", "Measurement Verification"

    requirement = models.ForeignKey(
        Requirement, on_delete=models.PROTECT, related_name="question_templates"
    )
    question = models.TextField()
    question_type = models.CharField(
        max_length=40,
        choices=QuestionType.choices,
        default=QuestionType.REQUIREMENT_VERIFICATION,
    )
    audit_objective = models.TextField(blank=True)
    expected_evidence = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Q[{self.requirement.requirement_code}]: {self.question[:60]}"


class FrameworkRelationship(TimestampedModel):
    class RelationshipType(models.TextChoices):
        EQUIVALENT = "equivalent", "Equivalent"
        RELATED = "related", "Related"
        PARTIAL_OVERLAP = "partial_overlap", "Partial Overlap"

    source_requirement = models.ForeignKey(
        Requirement,
        on_delete=models.PROTECT,
        related_name="outgoing_relationships",
    )
    target_requirement = models.ForeignKey(
        Requirement,
        on_delete=models.PROTECT,
        related_name="incoming_relationships",
    )
    relationship_type = models.CharField(
        max_length=30,
        choices=RelationshipType.choices,
        default=RelationshipType.EQUIVALENT,
    )
    rationale = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["source_requirement", "target_requirement", "relationship_type"],
                name="unique_framework_relationship",
            )
        ]

    def __str__(self) -> str:
        src = self.source_requirement.requirement_code
        tgt = self.target_requirement.requirement_code
        return f"{src} {self.relationship_type} {tgt}"


class FrameworkImportLog(TimestampedModel):
    class Status(models.TextChoices):
        DRY_RUN = "dry_run", "Dry Run"
        COMMITTED = "committed", "Committed"
        FAILED = "failed", "Failed"

    pack_path = models.CharField(max_length=500)
    pack_checksum = models.CharField(max_length=64)
    edition = models.ForeignKey(
        FrameworkEdition,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="import_logs",
    )
    status = models.CharField(max_length=20, choices=Status.choices)
    report = models.JSONField(default=dict)
    imported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="framework_imports",
    )

    class Meta:
        ordering = ["-created_at"]
