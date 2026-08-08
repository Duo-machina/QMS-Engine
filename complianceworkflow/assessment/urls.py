from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import AssessmentRun, ControlAssessment, AssessmentEvidence
from .serializers import AssessmentRunSerializer, ControlAssessmentSerializer, AssessmentEvidenceSerializer
from .tasks import run_assessment_task


class AssessmentRunViewSet(viewsets.ModelViewSet):
    queryset = AssessmentRun.objects.all()
    serializer_class = AssessmentRunSerializer
    filterset_fields = ['framework', 'requested_by', 'status']
    search_fields = ['error_message', 'model_name']

    @action(detail=True, methods=['post'])
    def run(self, request, pk=None):
        assessment_run = self.get_object()
        task = run_assessment_task.delay(assessment_run.id)
        return Response({'task_id': task.id, 'assessment_run_id': assessment_run.id}, status=status.HTTP_202_ACCEPTED)


class ControlAssessmentViewSet(viewsets.ModelViewSet):
    queryset = ControlAssessment.objects.all()
    serializer_class = ControlAssessmentSerializer
    filterset_fields = ['assessment_run', 'control', 'status', 'score', 'confidence']
    search_fields = ['rationale', 'recommendation']


class AssessmentEvidenceViewSet(viewsets.ModelViewSet):
    queryset = AssessmentEvidence.objects.all()
    serializer_class = AssessmentEvidenceSerializer
    filterset_fields = ['control_assessment', 'evidence', 'relevance_score']
    search_fields = ['matched_text']


router = DefaultRouter()
router.register(r'runs', AssessmentRunViewSet)
router.register(r'controls', ControlAssessmentViewSet)
router.register(r'evidence', AssessmentEvidenceViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
