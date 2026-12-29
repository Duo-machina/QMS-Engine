from django.urls import include, path
from rest_framework import serializers
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ReadOnlyModelViewSet

from frameworks.models import (
    AuditQuestionTemplate,
    Clause,
    Framework,
    FrameworkEdition,
    FrameworkInstallation,
    GuidanceReference,
    Requirement,
)


class FrameworkEditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FrameworkEdition
        fields = [
            "id",
            "framework",
            "edition",
            "pack_version",
            "language",
            "published_on",
            "amendment_metadata",
            "status",
            "is_immutable",
        ]


class FrameworkSerializer(serializers.ModelSerializer):
    editions = FrameworkEditionSerializer(many=True, read_only=True)

    class Meta:
        model = Framework
        fields = ["id", "code", "name", "publisher", "description", "editions"]


class FrameworkInstallationSerializer(serializers.ModelSerializer):
    class Meta:
        model = FrameworkInstallation
        fields = ["id", "organization", "framework_edition", "adopted_on", "status"]


class ClauseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Clause
        fields = ["id", "edition", "parent", "clause_number", "title", "sequence"]


class GuidanceReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = GuidanceReference
        fields = ["id", "reference_type", "content", "source_reference"]


class AuditQuestionTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditQuestionTemplate
        fields = ["id", "question", "question_type", "audit_objective", "expected_evidence"]


class RequirementSerializer(serializers.ModelSerializer):
    guidance_references = GuidanceReferenceSerializer(many=True, read_only=True)
    question_templates = AuditQuestionTemplateSerializer(many=True, read_only=True)

    class Meta:
        model = Requirement
        fields = [
            "id",
            "edition",
            "clause",
            "requirement_code",
            "title",
            "interpretation",
            "requirement_type",
            "guidance_references",
            "question_templates",
        ]


class FrameworkViewSet(ReadOnlyModelViewSet):
    queryset = Framework.objects.prefetch_related("editions").all()
    serializer_class = FrameworkSerializer
    search_fields = ["code", "name"]


class FrameworkEditionViewSet(ReadOnlyModelViewSet):
    queryset = FrameworkEdition.objects.select_related("framework").all()
    serializer_class = FrameworkEditionSerializer
    filterset_fields = ["framework", "status"]


class FrameworkInstallationViewSet(ReadOnlyModelViewSet):
    queryset = FrameworkInstallation.objects.select_related(
        "organization", "framework_edition__framework"
    ).all()
    serializer_class = FrameworkInstallationSerializer
    filterset_fields = ["organization", "status"]


class RequirementViewSet(ReadOnlyModelViewSet):
    queryset = (
        Requirement.objects.select_related("edition__framework", "clause")
        .prefetch_related("guidance_references", "question_templates")
        .all()
    )
    serializer_class = RequirementSerializer
    filterset_fields = ["edition", "clause", "requirement_type"]
    search_fields = ["requirement_code", "title", "interpretation"]


router = DefaultRouter()
router.register("catalog", FrameworkViewSet, basename="framework")
router.register("editions", FrameworkEditionViewSet, basename="framework-edition")
router.register("installations", FrameworkInstallationViewSet, basename="framework-installation")
router.register("requirements", RequirementViewSet, basename="requirement")

urlpatterns = [path("", include(router.urls))]
