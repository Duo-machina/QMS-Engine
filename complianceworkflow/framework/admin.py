from django.contrib import admin
from .models import Framework, Clause, Control, EvidenceRequirement


@admin.register(Framework)
class FrameworkAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'version', 'created_at']
    search_fields = ['code', 'name']


@admin.register(Clause)
class ClauseAdmin(admin.ModelAdmin):
    list_display = ['framework', 'code', 'title', 'parent', 'order']
    list_filter = ['framework']
    search_fields = ['code', 'title']
    raw_id_fields = ['parent']


@admin.register(Control)
class ControlAdmin(admin.ModelAdmin):
    list_display = ['framework', 'clause', 'code', 'title']
    list_filter = ['framework', 'clause']
    search_fields = ['code', 'title', 'objective']


@admin.register(EvidenceRequirement)
class EvidenceRequirementAdmin(admin.ModelAdmin):
    list_display = ['control', 'evidence_type', 'title', 'mandatory']
    list_filter = ['evidence_type', 'mandatory']
    search_fields = ['title', 'control__code']
