from django.db import models
from organization.models import User


class WorkflowRule(models.Model):
    TRIGGER_TYPES = [
        ('evidence_expired', 'Evidence Expired'),
        ('audit_due', 'Audit Due'),
        ('capa_overdue', 'CAPA Overdue'),
        ('monitoring_event', 'Monitoring Event'),
        ('finding_created', 'Finding Created'),
        ('assessment_completed', 'Assessment Completed'),
        ('manual', 'Manual'),
    ]

    name = models.CharField(max_length=255)
    trigger_type = models.CharField(max_length=50, choices=TRIGGER_TYPES)
    conditions = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='workflow_rules')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class WorkflowAction(models.Model):
    ACTION_TYPES = [
        ('notify', 'Notify'),
        ('create_audit', 'Create Audit'),
        ('create_finding', 'Create Finding'),
        ('create_capa', 'Create CAPA'),
        ('assign_owner', 'Assign Owner'),
        ('escalate', 'Escalate'),
        ('webhook', 'Webhook'),
    ]

    rule = models.ForeignKey(WorkflowRule, on_delete=models.CASCADE, related_name='actions')
    action_type = models.CharField(max_length=50, choices=ACTION_TYPES)
    config = models.JSONField(default=dict, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['rule', 'order']

    def __str__(self):
        return f"{self.rule.name} - {self.get_action_type_display()}"


class WorkflowRun(models.Model):
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    rule = models.ForeignKey(WorkflowRule, on_delete=models.CASCADE, related_name='runs')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='queued')
    trigger_payload = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.rule.name} - {self.get_status_display()}"


class WorkflowActionRun(models.Model):
    STATUS_CHOICES = WorkflowRun.STATUS_CHOICES

    workflow_run = models.ForeignKey(WorkflowRun, on_delete=models.CASCADE, related_name='action_runs')
    action = models.ForeignKey(WorkflowAction, on_delete=models.CASCADE, related_name='runs')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='queued')
    output = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['workflow_run', 'action__order']

    def __str__(self):
        return f"{self.workflow_run} - {self.action}"
