from django.contrib import admin
from .models import Asset, Risk


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ['name', 'asset_type', 'classification', 'owner', 'created_at']
    list_filter = ['asset_type', 'classification']
    search_fields = ['name', 'description']
    raw_id_fields = ['owner']


@admin.register(Risk)
class RiskAdmin(admin.ModelAdmin):
    list_display = ['title', 'asset', 'risk_score', 'likelihood', 'impact', 'status', 'created_at']
    list_filter = ['status', 'likelihood', 'impact']
    search_fields = ['title', 'description', 'threat', 'vulnerability']
    raw_id_fields = ['asset', 'owner']
