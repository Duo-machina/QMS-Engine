from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import PolicyTemplate, PolicyDocument
from .serializers import PolicyTemplateSerializer, PolicyDocumentSerializer
from .tasks import generate_policy_document_task


class PolicyTemplateViewSet(viewsets.ModelViewSet):
    queryset = PolicyTemplate.objects.all()
    serializer_class = PolicyTemplateSerializer
    filterset_fields = ['document_type', 'framework', 'is_active']
    search_fields = ['name', 'prompt']


class PolicyDocumentViewSet(viewsets.ModelViewSet):
    queryset = PolicyDocument.objects.all()
    serializer_class = PolicyDocumentSerializer
    filterset_fields = ['template', 'document_type', 'status', 'owner', 'generated_by_ai']
    search_fields = ['title', 'content', 'generation_prompt']

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        document = self.get_object()
        task = generate_policy_document_task.delay(document.id)
        return Response({'task_id': task.id, 'policy_document_id': document.id}, status=status.HTTP_202_ACCEPTED)


router = DefaultRouter()
router.register(r'templates', PolicyTemplateViewSet)
router.register(r'documents', PolicyDocumentViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
