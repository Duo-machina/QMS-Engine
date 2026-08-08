from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import Framework, Clause, Control, EvidenceRequirement
from .serializers import FrameworkSerializer, ClauseSerializer, ControlSerializer, EvidenceRequirementSerializer


class FrameworkViewSet(viewsets.ModelViewSet):
    queryset = Framework.objects.all()
    serializer_class = FrameworkSerializer


class ClauseViewSet(viewsets.ModelViewSet):
    queryset = Clause.objects.all()
    serializer_class = ClauseSerializer
    filterset_fields = ['framework', 'parent']


class ControlViewSet(viewsets.ModelViewSet):
    queryset = Control.objects.all()
    serializer_class = ControlSerializer
    filterset_fields = ['framework', 'clause']


class EvidenceRequirementViewSet(viewsets.ModelViewSet):
    queryset = EvidenceRequirement.objects.all()
    serializer_class = EvidenceRequirementSerializer
    filterset_fields = ['control', 'evidence_type', 'mandatory']


router = DefaultRouter()
router.register(r'frameworks', FrameworkViewSet)
router.register(r'clauses', ClauseViewSet)
router.register(r'controls', ControlViewSet)
router.register(r'evidence-requirements', EvidenceRequirementViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
