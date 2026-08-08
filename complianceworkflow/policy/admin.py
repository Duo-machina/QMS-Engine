from django.contrib import admin
from .models import PolicyTemplate, PolicyDocument


@admin.register(PolicyTemplate)
class PolicyTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'document_type', 'framework', 'is_active', 'created_at']
    list_filter = ['document_type', 'framework', 'is_active']
    search_fields = ['name', 'prompt']
    raw_id_fields = ['framework']
    filter_horizontal = ['controls']


@admin.register(PolicyDocument)
class PolicyDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'document_type', 'version', 'status', 'owner', 'next_review_date']
    list_filter = ['document_type', 'status', 'generated_by_ai', 'next_review_date']
    search_fields = ['title', 'content']
    raw_id_fields = ['template', 'owner', 'approved_by']
