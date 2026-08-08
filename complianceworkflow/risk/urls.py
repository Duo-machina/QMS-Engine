from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import Asset, Risk
from .serializers import AssetSerializer, RiskSerializer


class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    filterset_fields = ['asset_type', 'classification', 'owner']


class RiskViewSet(viewsets.ModelViewSet):
    queryset = Risk.objects.all()
    serializer_class = RiskSerializer
    filterset_fields = ['asset', 'status', 'likelihood', 'impact']


router = DefaultRouter()
router.register(r'assets', AssetViewSet)
router.register(r'risks', RiskViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
