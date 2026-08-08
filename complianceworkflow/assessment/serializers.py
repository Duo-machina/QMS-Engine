from rest_framework import serializers
from .models import AssessmentRun, ControlAssessment, AssessmentEvidence


class AssessmentRunSerializer(serializers.ModelSerializer):
    framework_code = serializers.CharField(source='framework.code', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)

    class Meta:
        model = AssessmentRun
        fields = ['id', 'framework', 'framework_code', 'requested_by',
                  'requested_by_name', 'status', 'overall_score', 'model_name', 'started_at',
                  'completed_at', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ControlAssessmentSerializer(serializers.ModelSerializer):
    control_code = serializers.CharField(source='control.code', read_only=True)
    control_title = serializers.CharField(source='control.title', read_only=True)

    class Meta:
        model = ControlAssessment
        fields = ['id', 'assessment_run', 'control', 'control_code', 'control_title', 'status',
                  'score', 'confidence', 'rationale', 'recommendation', 'assessed_at']
        read_only_fields = ['assessed_at']


class AssessmentEvidenceSerializer(serializers.ModelSerializer):
    evidence_title = serializers.CharField(source='evidence.title', read_only=True)
    control_code = serializers.CharField(source='control_assessment.control.code', read_only=True)

    class Meta:
        model = AssessmentEvidence
        fields = ['id', 'control_assessment', 'control_code', 'evidence', 'evidence_title',
                  'matched_text', 'relevance_score', 'created_at']
        read_only_fields = ['created_at']
