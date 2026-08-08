from django.db import models
from organization.models import User
from findings.models import Finding


class CAPA(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('assigned', 'Assigned'),
        ('implemented', 'Implemented'),
        ('verified', 'Verified'),
        ('closed', 'Closed'),
    ]

    finding = models.ForeignKey(Finding, on_delete=models.CASCADE, related_name='capas')
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_capas')
    root_cause = models.TextField(help_text="Root cause analysis")
    action = models.TextField(help_text="Corrective and preventive action")
    due_date = models.DateField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='open')
    verification_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"CAPA for {self.finding} - {self.get_status_display()}"
