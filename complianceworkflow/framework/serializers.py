from rest_framework import serializers
from .models import Framework, Clause, Control, EvidenceRequirement


class FrameworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Framework
        fields = ['id', 'code', 'name', 'version', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ClauseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Clause
        fields = ['id', 'framework', 'parent', 'code', 'title', 'description', 'order', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ControlSerializer(serializers.ModelSerializer):
    clause_code = serializers.CharField(source='clause.code', read_only=True)
    clause_title = serializers.CharField(source='clause.title', read_only=True)

    class Meta:
        model = Control
        fields = ['id', 'framework', 'clause', 'clause_code', 'clause_title', 'code', 'title', 
                  'objective', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class EvidenceRequirementSerializer(serializers.ModelSerializer):
    control_code = serializers.CharField(source='control.code', read_only=True)
    control_title = serializers.CharField(source='control.title', read_only=True)

    class Meta:
        model = EvidenceRequirement
        fields = ['id', 'control', 'control_code', 'control_title', 'evidence_type', 'title', 
                  'description', 'mandatory', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
