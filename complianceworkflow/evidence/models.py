from django.db import models
from organization.models import User
from framework.models import Control


class Evidence(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('pending_review', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]

    EVIDENCE_TYPES = [
        ('policy', 'Policy'),
        ('procedure', 'Procedure'),
        ('record', 'Record'),
        ('document', 'Document'),
        ('log', 'Log'),
        ('report', 'Report'),
        ('certificate', 'Certificate'),
        ('screenshot', 'Screenshot'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    evidence_type = models.CharField(max_length=50, choices=EVIDENCE_TYPES)
    file = models.FileField(upload_to='evidence/%Y/%m/', null=True, blank=True)
    file_url = models.URLField(blank=True)  # For external links
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_evidence')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft')
    expiry_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class EvidenceControl(models.Model):
    evidence = models.ForeignKey(Evidence, on_delete=models.CASCADE, related_name='control_mappings')
    control = models.ForeignKey(Control, on_delete=models.CASCADE, related_name='evidence_mappings')
    confidence_score = models.IntegerField(null=True, blank=True, help_text="AI confidence score (0-100)")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['evidence', 'control']

    def __str__(self):
        return f"{self.evidence.title} -> {self.control.code}"