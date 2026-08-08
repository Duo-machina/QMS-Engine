from rest_framework import serializers
from .models import MonitoringSource, MonitoringRule, MonitoringEvent


class MonitoringSourceSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = MonitoringSource
        fields = ['id', 'name', 'source_type', 'status', 'config',
                  'last_checked_at', 'created_by', 'created_by_name', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class MonitoringRuleSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source='source.name', read_only=True)
    control_code = serializers.CharField(source='control.code', read_only=True)

    class Meta:
        model = MonitoringRule
        fields = ['id', 'source', 'source_name', 'name', 'description', 'control', 'control_code',
                  'condition', 'severity', 'create_finding', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class MonitoringEventSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source='source.name', read_only=True)
    rule_name = serializers.CharField(source='rule.name', read_only=True)

    class Meta:
        model = MonitoringEvent
        fields = ['id', 'source', 'source_name', 'rule', 'rule_name', 'finding', 'title',
                  'description', 'severity', 'resource_id', 'payload', 'status', 'detected_at',
                  'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
