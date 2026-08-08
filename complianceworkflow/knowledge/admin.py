from django.contrib import admin
from .models import KnowledgeCollection, KnowledgeDocument, KnowledgeChunk


@admin.register(KnowledgeCollection)
class KnowledgeCollectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'source_type', 'framework', 'is_active', 'created_at']
    list_filter = ['source_type', 'is_active', 'framework']
    search_fields = ['name', 'description']
    raw_id_fields = ['framework']


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'collection', 'status', 'uploaded_by', 'created_at']
    list_filter = ['status', 'collection']
    search_fields = ['title', 'content_hash', 'error_message']
    raw_id_fields = ['collection', 'evidence', 'uploaded_by']


@admin.register(KnowledgeChunk)
class KnowledgeChunkAdmin(admin.ModelAdmin):
    list_display = ['document', 'chunk_index', 'control', 'embedding_model', 'embedding_dimension', 'created_at']
    list_filter = ['embedding_model']
    search_fields = ['content', 'embedding_vector_id']
    raw_id_fields = ['document', 'control']
