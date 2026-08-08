from django.contrib import admin
from .models import AssessmentRun, ControlAssessment, AssessmentEvidence


@admin.register(AssessmentRun)
class AssessmentRunAdmin(admin.ModelAdmin):
    list_display = ['framework', 'status', 'overall_score', 'model_name', 'created_at']
    list_filter = ['status', 'framework', 'model_name']
    search_fields = ['error_message']
    raw_id_fields = ['framework', 'requested_by']


@admin.register(ControlAssessment)
class ControlAssessmentAdmin(admin.ModelAdmin):
    list_display = ['assessment_run', 'control', 'status', 'score', 'confidence', 'assessed_at']
    list_filter = ['status', 'score', 'confidence']
    search_fields = ['control__code', 'control__title', 'rationale', 'recommendation']
    raw_id_fields = ['assessment_run', 'control']


@admin.register(AssessmentEvidence)
class AssessmentEvidenceAdmin(admin.ModelAdmin):
    list_display = ['control_assessment', 'evidence', 'relevance_score', 'created_at']
    list_filter = ['relevance_score']
    search_fields = ['evidence__title', 'matched_text']
    raw_id_fields = ['control_assessment', 'evidence']
