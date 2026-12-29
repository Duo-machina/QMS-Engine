from django.urls import include, path
from rest_framework import serializers
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from processes.models import Process, ProcessInteraction, ProcessVersion


class ProcessVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessVersion
        fields = ["id", "version_number", "description", "effective_from", "approved_document"]


class ProcessSerializer(serializers.ModelSerializer):
    versions = ProcessVersionSerializer(many=True, read_only=True)

    class Meta:
        model = Process
        fields = [
            "id",
            "organization",
            "code",
            "name",
            "department",
            "owner",
            "purpose",
            "inputs",
            "outputs",
            "status",
            "versions",
        ]
        read_only_fields = ["id"]


class ProcessInteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessInteraction
        fields = ["id", "source_process", "target_process", "interaction_type", "description"]


class ProcessViewSet(ModelViewSet):
    queryset = (
        Process.objects.select_related("owner", "department").prefetch_related("versions").all()
    )
    serializer_class = ProcessSerializer
    filterset_fields = ["organization", "department", "owner", "status"]
    search_fields = ["code", "name", "purpose"]


class ProcessInteractionViewSet(ModelViewSet):
    queryset = ProcessInteraction.objects.all()
    serializer_class = ProcessInteractionSerializer


router = DefaultRouter()
router.register("interactions", ProcessInteractionViewSet, basename="process-interaction")
router.register("", ProcessViewSet, basename="process")

urlpatterns = [path("", include(router.urls))]
