from rest_framework import serializers
from .models import Evidence, EvidenceControl
from framework.serializers import ControlSerializer


class EvidenceSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)

    class Meta:
        model = Evidence
        fields = ['id', 'title', 'description', 'evidence_type', 
                  'file', 'file_url', 'uploaded_by', 'uploaded_by_name', 'status', 
                  'expiry_date', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class EvidenceControlSerializer(serializers.ModelSerializer):
    control_details = ControlSerializer(source='control', read_only=True)
    evidence_title = serializers.CharField(source='evidence.title', read_only=True)

    class Meta:
        model = EvidenceControl
        fields = ['id', 'evidence', 'evidence_title', 'control', 'control_details', 
                  'confidence_score', 'notes', 'created_at']
        read_only_fields = ['created_at']
