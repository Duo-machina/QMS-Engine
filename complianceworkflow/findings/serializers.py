from rest_framework import serializers
from .models import Finding
from audit.serializers import AuditSerializer


class FindingSerializer(serializers.ModelSerializer):
    audit_details = AuditSerializer(source='audit', read_only=True)
    framework_code = serializers.CharField(source='audit.framework.code', read_only=True)

    class Meta:
        model = Finding
        fields = ['id', 'audit', 'audit_details', 'framework_code', 'severity', 'description', 
                  'clause_reference', 'status', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
