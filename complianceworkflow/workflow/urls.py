from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import WorkflowRule, WorkflowAction, WorkflowRun, WorkflowActionRun
from .serializers import WorkflowRuleSerializer, WorkflowActionSerializer, WorkflowRunSerializer, WorkflowActionRunSerializer


class WorkflowRuleViewSet(viewsets.ModelViewSet):
    queryset = WorkflowRule.objects.all()
    serializer_class = WorkflowRuleSerializer
    filterset_fields = ['trigger_type', 'is_active', 'created_by']
    search_fields = ['name']


class WorkflowActionViewSet(viewsets.ModelViewSet):
    queryset = WorkflowAction.objects.all()
    serializer_class = WorkflowActionSerializer
    filterset_fields = ['rule', 'action_type', 'is_active']


class WorkflowRunViewSet(viewsets.ModelViewSet):
    queryset = WorkflowRun.objects.all()
    serializer_class = WorkflowRunSerializer
    filterset_fields = ['rule', 'status']
    search_fields = ['error_message']


class WorkflowActionRunViewSet(viewsets.ModelViewSet):
    queryset = WorkflowActionRun.objects.all()
    serializer_class = WorkflowActionRunSerializer
    filterset_fields = ['workflow_run', 'action', 'status']
    search_fields = ['error_message']


router = DefaultRouter()
router.register(r'rules', WorkflowRuleViewSet)
router.register(r'actions', WorkflowActionViewSet)
router.register(r'runs', WorkflowRunViewSet)
router.register(r'action-runs', WorkflowActionRunViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
