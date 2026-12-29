from django.urls import include, path
from rest_framework import serializers
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from controls.models import Control, ControlAssessment, RequirementControlMap


class ControlSerializer(serializers.ModelSerializer):
    class Meta:
        model = Control
        fields = [
            "id",
            "organization",
            "code",
            "name",
            "description",
            "control_type",
            "owner",
            "status",
        ]
        read_only_fields = ["id"]


class RequirementControlMapSerializer(serializers.ModelSerializer):
    class Meta:
        model = RequirementControlMap
        fields = ["id", "requirement", "control", "mapping_strength", "rationale"]


class ControlAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ControlAssessment
        fields = ["id", "control", "assessor", "result", "assessed_at", "notes"]


class ControlViewSet(ModelViewSet):
    queryset = Control.objects.select_related("owner").all()
    serializer_class = ControlSerializer
    filterset_fields = ["organization", "control_type", "status", "owner"]
    search_fields = ["code", "name", "description"]


class RequirementControlMapViewSet(ModelViewSet):
    queryset = RequirementControlMap.objects.select_related("requirement", "control").all()
    serializer_class = RequirementControlMapSerializer


class ControlAssessmentViewSet(ModelViewSet):
    queryset = ControlAssessment.objects.select_related("control", "assessor").all()
    serializer_class = ControlAssessmentSerializer


router = DefaultRouter()
router.register("mappings", RequirementControlMapViewSet, basename="requirement-control-map")
router.register("assessments", ControlAssessmentViewSet, basename="control-assessment")
router.register("", ControlViewSet, basename="control")

urlpatterns = [path("", include(router.urls))]
