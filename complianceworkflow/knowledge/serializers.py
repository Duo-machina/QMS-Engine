from rest_framework import serializers
from .models import KnowledgeCollection, KnowledgeDocument, KnowledgeChunk


class KnowledgeCollectionSerializer(serializers.ModelSerializer):
    framework_code = serializers.CharField(source='framework.code', read_only=True)

    class Meta:
        model = KnowledgeCollection
        fields = ['id', 'name', 'source_type', 'framework', 'framework_code',
                  'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    collection_name = serializers.CharField(source='collection.name', read_only=True)
    evidence_title = serializers.CharField(source='evidence.title', read_only=True)
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)

    class Meta:
        model = KnowledgeDocument
        fields = ['id', 'collection', 'collection_name', 'title', 'evidence', 'evidence_title',
                  'uploaded_by', 'uploaded_by_name', 'content_hash', 'status', 'error_message',
                  'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class KnowledgeChunkSerializer(serializers.ModelSerializer):
    document_title = serializers.CharField(source='document.title', read_only=True)
    control_code = serializers.CharField(source='control.code', read_only=True)

    class Meta:
        model = KnowledgeChunk
        fields = ['id', 'document', 'document_title', 'control', 'control_code', 'chunk_index',
                  'content', 'token_count', 'embedding_model', 'embedding_vector_id',
                  'embedding', 'embedding_dimension', 'metadata', 'created_at']
        read_only_fields = ['created_at']
