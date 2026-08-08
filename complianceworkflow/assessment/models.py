from django.db import models
from organization.models import User
from framework.models import Framework, Control
from evidence.models import Evidence


class AssessmentRun(models.Model):
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    framework = models.ForeignKey(Framework, on_delete=models.CASCADE, related_name='assessment_runs')
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assessment_runs')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='queued')
    overall_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    model_name = models.CharField(max_length=100, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.framework.code} assessment"


class ControlAssessment(models.Model):
    STATUS_CHOICES = [
        ('compliant', 'Compliant'),
        ('partial', 'Partial'),
        ('non_compliant', 'Non Compliant'),
        ('not_applicable', 'Not Applicable'),
        ('not_assessed', 'Not Assessed'),
    ]

    assessment_run = models.ForeignKey(AssessmentRun, on_delete=models.CASCADE, related_name='control_assessments')
    control = models.ForeignKey(Control, on_delete=models.CASCADE, related_name='assessments')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='not_assessed')
    score = models.PositiveIntegerField(default=0)
    confidence = models.PositiveIntegerField(default=0)
    rationale = models.TextField(blank=True)
    recommendation = models.TextField(blank=True)
    assessed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['assessment_run', 'control__code']
        unique_together = ['assessment_run', 'control']

    def __str__(self):
        return f"{self.control.code} - {self.get_status_display()}"


class AssessmentEvidence(models.Model):
    control_assessment = models.ForeignKey(ControlAssessment, on_delete=models.CASCADE, related_name='evidence_links')
    evidence = models.ForeignKey(Evidence, on_delete=models.CASCADE, related_name='assessment_links')
    matched_text = models.TextField(blank=True)
    relevance_score = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-relevance_score']
        unique_together = ['control_assessment', 'evidence']

    def __str__(self):
        return f"{self.evidence.title} -> {self.control_assessment.control.code}"
