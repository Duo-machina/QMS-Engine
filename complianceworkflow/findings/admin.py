from django.contrib import admin
from .models import Finding


@admin.register(Finding)
class FindingAdmin(admin.ModelAdmin):
    list_display = ['audit', 'severity', 'status', 'clause_reference', 'created_at']
    list_filter = ['severity', 'status', 'audit__framework']
    search_fields = ['description', 'clause_reference']
    raw_id_fields = ['audit']
