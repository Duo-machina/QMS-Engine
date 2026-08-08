from django.db import models
from organization.models import User


class Asset(models.Model):
    CLASSIFICATION_CHOICES = [
        ('public', 'Public'),
        ('internal', 'Internal'),
        ('confidential', 'Confidential'),
        ('restricted', 'Restricted'),
    ]

    ASSET_TYPE_CHOICES = [
        ('hardware', 'Hardware'),
        ('software', 'Software'),
        ('data', 'Data'),
        ('document', 'Document'),
        ('service', 'Service'),
        ('facility', 'Facility'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=255)
    asset_type = models.CharField(max_length=50, choices=ASSET_TYPE_CHOICES)
    classification = models.CharField(max_length=50, choices=CLASSIFICATION_CHOICES)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_assets')
    location = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Risk(models.Model):
    LIKELIHOOD_CHOICES = [(i, str(i)) for i in range(1, 6)]
    IMPACT_CHOICES = [(i, str(i)) for i in range(1, 6)]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('mitigating', 'Mitigating'),
        ('mitigated', 'Mitigated'),
        ('accepted', 'Accepted'),
        ('closed', 'Closed'),
    ]

    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='risks')
    title = models.CharField(max_length=255)
    description = models.TextField()
    threat = models.TextField(help_text="Description of the threat")
    vulnerability = models.TextField(help_text="Description of the vulnerability")
    likelihood = models.IntegerField(choices=LIKELIHOOD_CHOICES)
    impact = models.IntegerField(choices=IMPACT_CHOICES)
    risk_score = models.IntegerField(editable=False, help_text="Calculated as Likelihood × Impact")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='open')
    mitigation_plan = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_risks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-risk_score', '-created_at']

    def save(self, *args, **kwargs):
        self.risk_score = self.likelihood * self.impact
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} (Risk Score: {self.risk_score})"
