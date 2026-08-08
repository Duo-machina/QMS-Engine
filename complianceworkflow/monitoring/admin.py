from django.contrib import admin
from .models import MonitoringSource, MonitoringRule, MonitoringEvent


@admin.register(MonitoringSource)
class MonitoringSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'source_type', 'status', 'last_checked_at', 'created_at']
    list_filter = ['source_type', 'status']
    search_fields = ['name']
    raw_id_fields = ['created_by']


@admin.register(MonitoringRule)
class MonitoringRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'source', 'control', 'severity', 'create_finding', 'is_active']
    list_filter = ['severity', 'create_finding', 'is_active']
    search_fields = ['name', 'description']
    raw_id_fields = ['source', 'control']


@admin.register(MonitoringEvent)
class MonitoringEventAdmin(admin.ModelAdmin):
    list_display = ['title', 'source', 'rule', 'severity', 'status', 'detected_at']
    list_filter = ['severity', 'status', 'detected_at']
    search_fields = ['title', 'description', 'resource_id']
    raw_id_fields = ['source', 'rule', 'finding']
