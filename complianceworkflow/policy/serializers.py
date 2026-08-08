from rest_framework import serializers
from .models import PolicyTemplate, PolicyDocument


class PolicyTemplateSerializer(serializers.ModelSerializer):
    framework_code = serializers.CharField(source='framework.code', read_only=True)

    class Meta:
        model = PolicyTemplate
        fields = ['id', 'name', 'document_type', 'framework', 'framework_code', 'controls',
                  'prompt', 'outline', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class PolicyDocumentSerializer(serializers.ModelSerializer):
    template_name = serializers.CharField(source='template.name', read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)

    class Meta:
        model = PolicyDocument
        fields = ['id', 'template', 'template_name', 'title',
                  'document_type', 'content', 'version', 'status', 'owner', 'owner_name',
                  'generated_by_ai', 'generation_prompt', 'approved_by', 'approved_by_name',
                  'approved_at', 'next_review_date', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
