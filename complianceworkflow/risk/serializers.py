from rest_framework import serializers
from .models import Asset, Risk


class AssetSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)

    class Meta:
        model = Asset
        fields = ['id', 'name', 'asset_type', 'classification', 
                  'owner', 'owner_name', 'location', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class RiskSerializer(serializers.ModelSerializer):
    asset_name = serializers.CharField(source='asset.name', read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)

    class Meta:
        model = Risk
        fields = ['id', 'asset', 'asset_name', 'title', 'description', 
                  'threat', 'vulnerability', 'likelihood', 'impact', 'risk_score', 'status', 
                  'mitigation_plan', 'owner', 'owner_name', 'created_at', 'updated_at']
        read_only_fields = ['risk_score', 'created_at', 'updated_at']
