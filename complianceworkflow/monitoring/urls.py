from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import MonitoringSource, MonitoringRule, MonitoringEvent
from .serializers import MonitoringSourceSerializer, MonitoringRuleSerializer, MonitoringEventSerializer
from .tasks import triage_monitoring_event_task


class MonitoringSourceViewSet(viewsets.ModelViewSet):
    queryset = MonitoringSource.objects.all()
    serializer_class = MonitoringSourceSerializer
    filterset_fields = ['source_type', 'status', 'created_by']
    search_fields = ['name']


class MonitoringRuleViewSet(viewsets.ModelViewSet):
    queryset = MonitoringRule.objects.all()
    serializer_class = MonitoringRuleSerializer
    filterset_fields = ['source', 'control', 'severity', 'create_finding', 'is_active']
    search_fields = ['name', 'description']


class MonitoringEventViewSet(viewsets.ModelViewSet):
    queryset = MonitoringEvent.objects.all()
    serializer_class = MonitoringEventSerializer
    filterset_fields = ['source', 'rule', 'finding', 'severity', 'status']
    search_fields = ['title', 'description', 'resource_id']

    @action(detail=True, methods=['post'])
    def triage(self, request, pk=None):
        event = self.get_object()
        task = triage_monitoring_event_task.delay(event.id)
        return Response({'task_id': task.id, 'event_id': event.id}, status=status.HTTP_202_ACCEPTED)


router = DefaultRouter()
router.register(r'sources', MonitoringSourceViewSet)
router.register(r'rules', MonitoringRuleViewSet)
router.register(r'events', MonitoringEventViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
