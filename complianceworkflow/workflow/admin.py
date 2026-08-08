from django.contrib import admin
from .models import WorkflowRule, WorkflowAction, WorkflowRun, WorkflowActionRun


@admin.register(WorkflowRule)
class WorkflowRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'trigger_type', 'is_active', 'created_at']
    list_filter = ['trigger_type', 'is_active']
    search_fields = ['name']
    raw_id_fields = ['created_by']


@admin.register(WorkflowAction)
class WorkflowActionAdmin(admin.ModelAdmin):
    list_display = ['rule', 'action_type', 'order', 'is_active', 'created_at']
    list_filter = ['action_type', 'is_active']
    raw_id_fields = ['rule']


@admin.register(WorkflowRun)
class WorkflowRunAdmin(admin.ModelAdmin):
    list_display = ['rule', 'status', 'started_at', 'completed_at', 'created_at']
    list_filter = ['status']
    search_fields = ['error_message']
    raw_id_fields = ['rule']


@admin.register(WorkflowActionRun)
class WorkflowActionRunAdmin(admin.ModelAdmin):
    list_display = ['workflow_run', 'action', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['error_message']
    raw_id_fields = ['workflow_run', 'action']
