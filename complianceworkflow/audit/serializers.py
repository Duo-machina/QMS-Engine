from rest_framework import serializers
from .models import AuditProgram, Audit
from framework.serializers import FrameworkSerializer
from organization.serializers import UserSerializer


class AuditProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditProgram
        fields = ['id', 'year', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class AuditSerializer(serializers.ModelSerializer):
    framework_details = FrameworkSerializer(source='framework', read_only=True)
    auditor_details = UserSerializer(source='auditor', read_only=True)
    program_year = serializers.IntegerField(source='audit_program.year', read_only=True)

    class Meta:
        model = Audit
        fields = ['id', 'audit_program', 'program_year', 'framework', 'framework_details', 
                  'auditor', 'auditor_details', 'scope', 'planned_date', 'actual_date', 
                  'status', 'notes', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
