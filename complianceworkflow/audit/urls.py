from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import AuditProgram, Audit
from .serializers import AuditProgramSerializer, AuditSerializer


class AuditProgramViewSet(viewsets.ModelViewSet):
    queryset = AuditProgram.objects.all()
    serializer_class = AuditProgramSerializer
    filterset_fields = ['year']


class AuditViewSet(viewsets.ModelViewSet):
    queryset = Audit.objects.all()
    serializer_class = AuditSerializer
    filterset_fields = ['audit_program', 'framework', 'auditor', 'status']


router = DefaultRouter()
router.register(r'programs', AuditProgramViewSet)
router.register(r'audits', AuditViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
