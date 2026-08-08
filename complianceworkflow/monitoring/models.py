from django.db import models
from organization.models import User
from framework.models import Control
from findings.models import Finding


class MonitoringSource(models.Model):
    SOURCE_TYPES = [
        ('github', 'GitHub'),
        ('gitlab', 'GitLab'),
        ('aws', 'AWS'),
        ('azure', 'Azure'),
        ('google_workspace', 'Google Workspace'),
        ('microsoft_365', 'Microsoft 365'),
        ('manual', 'Manual'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('error', 'Error'),
        ('disabled', 'Disabled'),
    ]

    name = models.CharField(max_length=255)
    source_type = models.CharField(max_length=50, choices=SOURCE_TYPES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='active')
    config = models.JSONField(default=dict, blank=True)
    last_checked_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='monitoring_sources')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class MonitoringRule(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    source = models.ForeignKey(MonitoringSource, on_delete=models.CASCADE, related_name='rules')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    control = models.ForeignKey(Control, on_delete=models.SET_NULL, null=True, blank=True, related_name='monitoring_rules')
    condition = models.JSONField(default=dict, blank=True)
    severity = models.CharField(max_length=50, choices=SEVERITY_CHOICES, default='medium')
    create_finding = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['source', 'name']

    def __str__(self):
        return self.name


class MonitoringEvent(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('triaged', 'Triaged'),
        ('accepted', 'Accepted'),
        ('remediated', 'Remediated'),
        ('ignored', 'Ignored'),
    ]

    source = models.ForeignKey(MonitoringSource, on_delete=models.CASCADE, related_name='events')
    rule = models.ForeignKey(MonitoringRule, on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    finding = models.ForeignKey(Finding, on_delete=models.SET_NULL, null=True, blank=True, related_name='monitoring_events')
    title = models.CharField(max_length=255)
    description = models.TextField()
    severity = models.CharField(max_length=50, choices=MonitoringRule.SEVERITY_CHOICES, default='medium')
    resource_id = models.CharField(max_length=255, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new')
    detected_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-detected_at', '-created_at']

    def __str__(self):
        return self.title
