from rest_framework import serializers
from .models import CAPA
from findings.serializers import FindingSerializer
from organization.serializers import UserSerializer


class CAPASerializer(serializers.ModelSerializer):
    finding_details = FindingSerializer(source='finding', read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)

    class Meta:
        model = CAPA
        fields = ['id', 'finding', 'finding_details', 'owner', 'owner_name', 'root_cause', 
                  'action', 'due_date', 'status', 'verification_notes', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
