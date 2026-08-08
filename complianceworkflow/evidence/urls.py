from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import Evidence, EvidenceControl
from .serializers import EvidenceSerializer, EvidenceControlSerializer


class EvidenceViewSet(viewsets.ModelViewSet):
    queryset = Evidence.objects.all()
    serializer_class = EvidenceSerializer
    filterset_fields = ['evidence_type', 'status', 'uploaded_by']


class EvidenceControlViewSet(viewsets.ModelViewSet):
    queryset = EvidenceControl.objects.all()
    serializer_class = EvidenceControlSerializer
    filterset_fields = ['evidence', 'control']


router = DefaultRouter()
router.register(r'evidence', EvidenceViewSet)
router.register(r'mappings', EvidenceControlViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
