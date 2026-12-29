from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models.base import OrganizationOwnedModel, TimestampedModel
from core.services.exceptions import ResourceLockedError


class AuditProgramme(OrganizationOwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    name = models.CharField(max_length=255)
    period_start = models.DateField()
    period_end = models.DateField()
    objectives = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="audit_programmes"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["-period_start"]

    def __str__(self) -> str:
        return self.name


class Audit(OrganizationOwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PLANNED = "planned", "Planned"
        IN_PREPARATION = "in_preparation", "In Preparation"
        IN_PROGRESS = "in_progress", "In Progress"
        FINDINGS_REVIEW = "findings_review", "Findings Review"
        REPORT_DRAFT = "report_draft", "Report Draft"
        REPORT_REVIEW = "report_review", "Report Review"
        ISSUED = "issued", "Issued"
        CLOSED = "closed", "Closed"

    programme = models.ForeignKey(AuditProgramme, on_delete=models.PROTECT, related_name="audits")
    audit_code = models.CharField(max_length=40)
    title = models.CharField(max_length=255)
    scope_summary = models.TextField(blank=True)
    lead_auditor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="led_audits"
    )
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    plan_approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    plan_approved_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.DRAFT, db_index=True
    )

    class Meta:
        ordering = ["-planned_start"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "audit_code"],
                name="unique_audit_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.audit_code} — {self.title}"


class AuditScope(TimestampedModel):
    audit = models.OneToOneField(Audit, on_delete=models.PROTECT, related_name="scope")
    departments = models.ManyToManyField(
        "organization.Department", blank=True, related_name="audits"
    )
    locations = models.ManyToManyField("organization.Location", blank=True, related_name="audits")
    processes = models.ManyToManyField("processes.Process", blank=True, related_name="audits")
    framework_editions = models.ManyToManyField(
        "frameworks.FrameworkEdition", blank=True, related_name="audits"
    )


class AuditCriteria(TimestampedModel):
    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="criteria")
    requirement = models.ForeignKey(
        "frameworks.Requirement", on_delete=models.PROTECT, related_name="audit_criteria"
    )
    criteria_notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["audit", "requirement"],
                name="unique_audit_requirement_criterion",
            )
        ]


class AuditAssignment(TimestampedModel):
    class Role(models.TextChoices):
        LEAD_AUDITOR = "lead_auditor", "Lead Auditor"
        AUDITOR = "auditor", "Auditor"
        AUDITEE = "auditee", "Auditee"
        OBSERVER = "observer", "Observer"

    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="assignments")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="audit_assignments"
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.AUDITOR)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["audit", "user"],
                name="unique_user_assignment_per_audit",
            )
        ]


class AuditorDeclaration(TimestampedModel):
    assignment = models.OneToOneField(
        AuditAssignment, on_delete=models.PROTECT, related_name="declaration"
    )
    no_conflict_confirmed = models.BooleanField(default=False)
    conflict_details = models.TextField(blank=True)
    compensating_arrangement = models.TextField(blank=True)
    declared_at = models.DateTimeField(default=timezone.now)


class AuditChecklist(TimestampedModel):
    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="checklists")
    title = models.CharField(max_length=255)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-version"]


class AuditQuestion(TimestampedModel):
    checklist = models.ForeignKey(
        AuditChecklist, on_delete=models.PROTECT, related_name="questions"
    )
    requirement = models.ForeignKey(
        "frameworks.Requirement",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_questions",
    )
    question = models.TextField()
    question_type = models.CharField(max_length=40, default="requirement_verification")
    audit_objective = models.TextField(blank=True)
    expected_evidence = models.TextField(blank=True)
    verification_method = models.CharField(max_length=80, blank=True)
    mandatory = models.BooleanField(default=True)
    sequence = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sequence", "created_at"]


class AuditResponse(TimestampedModel):
    class Result(models.TextChoices):
        CONFORMING = "conforming", "Conforming"
        NONCONFORMING = "nonconforming", "Nonconforming"
        PARTIALLY_CONFORMING = "partially_conforming", "Partially Conforming"
        NOT_APPLICABLE = "not_applicable", "Not Applicable"
        NOT_VERIFIED = "not_verified", "Not Verified"
        FURTHER_INVESTIGATION = "further_investigation", "Further Investigation Required"

    question = models.ForeignKey(AuditQuestion, on_delete=models.PROTECT, related_name="responses")
    result = models.CharField(max_length=30, choices=Result.choices)
    response_notes = models.TextField(blank=True)
    auditor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="audit_responses"
    )
    responded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-responded_at"]


class AuditSample(TimestampedModel):
    response = models.ForeignKey(AuditResponse, on_delete=models.PROTECT, related_name="samples")
    sample_methodology = models.CharField(max_length=120, blank=True)
    sample_description = models.TextField()
    sample_reference = models.CharField(max_length=120, blank=True)
    result = models.CharField(max_length=40, default="conforming")


class AuditObservation(TimestampedModel):
    class Classification(models.TextChoices):
        POSITIVE = "positive", "Positive Practice"
        OBSERVATION = "observation", "Observation"
        OFI = "ofi", "Opportunity for Improvement"
        POTENTIAL_NC = "potential_nc", "Potential Nonconformity"

    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="observations")
    process = models.ForeignKey(
        "processes.Process", on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    description = models.TextField()
    classification = models.CharField(
        max_length=30, choices=Classification.choices, default=Classification.OBSERVATION
    )
    evidence_reference = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    recorded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-recorded_at"]


class AuditEvidenceLink(TimestampedModel):
    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="evidence_links")
    response = models.ForeignKey(
        AuditResponse,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="evidence_links",
    )
    evidence_version = models.ForeignKey(
        "evidence.EvidenceVersion",
        on_delete=models.PROTECT,
        related_name="audit_links",
    )
    relationship_type = models.CharField(max_length=40, default="reviewed")
    linked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )


class AuditFinding(OrganizationOwnedModel):
    class Classification(models.TextChoices):
        MAJOR_NC = "major_nc", "Major Nonconformity"
        MINOR_NC = "minor_nc", "Minor Nonconformity"
        OBSERVATION = "observation", "Observation"
        OFI = "ofi", "Opportunity for Improvement"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        VALIDATED = "validated", "Validated"
        RETURNED = "returned", "Returned for Revision"

    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="findings")
    finding_code = models.CharField(max_length=40)
    requirement = models.ForeignKey(
        "frameworks.Requirement",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_findings",
    )
    classification = models.CharField(
        max_length=20, choices=Classification.choices, default=Classification.MINOR_NC
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    objective_evidence = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_findings"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True
    )

    class Meta:
        ordering = ["finding_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "finding_code"],
                name="unique_finding_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.finding_code} — {self.title}"


class AuditReport(TimestampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "in_review", "In Review"
        ISSUED = "issued", "Issued"

    audit = models.ForeignKey(Audit, on_delete=models.PROTECT, related_name="reports")
    version = models.PositiveIntegerField(default=1)
    executive_summary = models.TextField(blank=True)
    conclusion = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    is_immutable = models.BooleanField(default=False)
    amendment_of = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="amendments"
    )

    class Meta:
        ordering = ["-version"]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            prev = AuditReport.objects.filter(pk=self.pk).values("is_immutable").first()
            if prev and prev["is_immutable"]:
                raise ResourceLockedError(
                    "Issued audit reports are immutable. Create an amendment instead."
                )
        super().save(*args, **kwargs)
