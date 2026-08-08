from rest_framework import serializers
from .models import WorkflowRule, WorkflowAction, WorkflowRun, WorkflowActionRun


class WorkflowRuleSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = WorkflowRule
        fields = ['id', 'name', 'trigger_type', 'conditions',
                  'is_active', 'created_by', 'created_by_name', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class WorkflowActionSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source='rule.name', read_only=True)

    class Meta:
        model = WorkflowAction
        fields = ['id', 'rule', 'rule_name', 'action_type', 'config', 'order', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class WorkflowRunSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source='rule.name', read_only=True)

    class Meta:
        model = WorkflowRun
        fields = ['id', 'rule', 'rule_name', 'status', 'trigger_payload', 'started_at',
                  'completed_at', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class WorkflowActionRunSerializer(serializers.ModelSerializer):
    action_type = serializers.CharField(source='action.action_type', read_only=True)

    class Meta:
        model = WorkflowActionRun
        fields = ['id', 'workflow_run', 'action', 'action_type', 'status', 'output',
                  'error_message', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
