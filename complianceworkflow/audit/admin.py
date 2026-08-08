from django.contrib import admin
from .models import AuditProgram, Audit


@admin.register(AuditProgram)
class AuditProgramAdmin(admin.ModelAdmin):
    list_display = ['year', 'created_at']
    list_filter = ['year']


@admin.register(Audit)
class AuditAdmin(admin.ModelAdmin):
    list_display = ['framework', 'auditor', 'scope', 'planned_date', 'actual_date', 'status', 'created_at']
    list_filter = ['status', 'framework', 'planned_date']
    search_fields = ['scope', 'notes']
    raw_id_fields = ['audit_program', 'auditor']
