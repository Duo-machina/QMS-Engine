from django.contrib import admin
from .models import Evidence, EvidenceControl


@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ['title', 'evidence_type', 'status', 'uploaded_by', 'created_at']
    list_filter = ['evidence_type', 'status']
    search_fields = ['title', 'description']
    raw_id_fields = ['uploaded_by']


@admin.register(EvidenceControl)
class EvidenceControlAdmin(admin.ModelAdmin):
    list_display = ['evidence', 'control', 'confidence_score', 'created_at']
    list_filter = ['control__framework']
    search_fields = ['evidence__title', 'control__code']
    raw_id_fields = ['evidence', 'control']
