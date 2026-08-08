from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import KnowledgeCollection, KnowledgeDocument, KnowledgeChunk
from .serializers import KnowledgeCollectionSerializer, KnowledgeDocumentSerializer, KnowledgeChunkSerializer
from .tasks import index_knowledge_document_task


class KnowledgeCollectionViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeCollection.objects.all()
    serializer_class = KnowledgeCollectionSerializer
    filterset_fields = ['source_type', 'framework', 'is_active']
    search_fields = ['name', 'description']


class KnowledgeDocumentViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeDocument.objects.all()
    serializer_class = KnowledgeDocumentSerializer
    filterset_fields = ['collection', 'evidence', 'uploaded_by', 'status']
    search_fields = ['title', 'error_message']

    @action(detail=True, methods=['post'])
    def index(self, request, pk=None):
        document = self.get_object()
        task = index_knowledge_document_task.delay(document.id)
        return Response({'task_id': task.id, 'document_id': document.id}, status=status.HTTP_202_ACCEPTED)


class KnowledgeChunkViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeChunk.objects.all()
    serializer_class = KnowledgeChunkSerializer
    filterset_fields = ['document', 'control', 'embedding_model']
    search_fields = ['content', 'metadata']


router = DefaultRouter()
router.register(r'collections', KnowledgeCollectionViewSet)
router.register(r'documents', KnowledgeDocumentViewSet)
router.register(r'chunks', KnowledgeChunkViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
