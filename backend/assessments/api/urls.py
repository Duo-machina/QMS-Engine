from django.urls import include, path
from rest_framework import serializers
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from assessments.models import AssessmentItem, ReadinessAssessment


class AssessmentItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentItem
        fields = [
            "id",
            "assessment",
            "requirement",
            "result",
            "notes",
            "assessed_by",
            "assessed_at",
        ]


class ReadinessAssessmentSerializer(serializers.ModelSerializer):
    items = AssessmentItemSerializer(many=True, read_only=True)

    class Meta:
        model = ReadinessAssessment
        fields = [
            "id",
            "organization",
            "title",
            "framework_edition",
            "scope",
            "owner",
            "status",
            "items",
        ]


class ReadinessAssessmentViewSet(ModelViewSet):
    queryset = (
        ReadinessAssessment.objects.select_related("framework_edition__framework", "owner")
        .prefetch_related("items")
        .all()
    )
    serializer_class = ReadinessAssessmentSerializer


class AssessmentItemViewSet(ModelViewSet):
    queryset = AssessmentItem.objects.all()
    serializer_class = AssessmentItemSerializer


router = DefaultRouter()
router.register("items", AssessmentItemViewSet, basename="assessment-item")
router.register("", ReadinessAssessmentViewSet, basename="readiness-assessment")

urlpatterns = [path("", include(router.urls))]
