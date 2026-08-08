from django.db import models
from audit.models import Audit


class Finding(models.Model):
    SEVERITY_CHOICES = [
        ('minor', 'Minor'),
        ('major', 'Major'),
        ('observation', 'Observation'),
        ('opportunity', 'Opportunity for Improvement'),
    ]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    audit = models.ForeignKey(Audit, on_delete=models.CASCADE, related_name='findings', null=True, blank=True)
    severity = models.CharField(max_length=50, choices=SEVERITY_CHOICES)
    description = models.TextField()
    clause_reference = models.CharField(max_length=100, blank=True, help_text="Reference to specific clause/control")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-severity', '-created_at']

    def __str__(self):
        framework_code = self.audit.framework.code if self.audit and self.audit.framework else 'No Audit'
        return f"{self.get_severity_display()} - {framework_code}"
