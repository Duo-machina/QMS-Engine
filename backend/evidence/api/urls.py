from django.urls import include, path
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from core.api.exception_handler import reject_status_field
from core.api.idempotency import execute_idempotent
from core.storage import build_storage_key, generate_presigned_upload_target
from evidence.models import EvidenceRecord, EvidenceVersion
from evidence.services.lifecycle import (
    confirm_stored_evidence_version,
    review_evidence,
    start_evidence_review,
)


class EvidenceVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvidenceVersion
        fields = [
            "id",
            "version_number",
            "storage_key",
            "checksum_sha256",
            "mime_type",
            "size_bytes",
            "original_filename",
            "collected_at",
            "uploaded_by",
        ]
        read_only_fields = fields


class EvidenceRecordSerializer(serializers.ModelSerializer):
    versions = EvidenceVersionSerializer(many=True, read_only=True)

    class Meta:
        model = EvidenceRecord
        fields = [
            "id",
            "organization",
            "title",
            "description",
            "source_type",
            "owner",
            "classification",
            "expiry_date",
            "current_version",
            "status",
            "versions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "current_version", "status", "created_at", "updated_at"]

    def validate(self, attrs):
        if self.initial_data:
            reject_status_field(self.initial_data)
        return attrs


class EvidenceUploadTicketView(APIView):
    """Step 1 of two-step API upload: request upload authorization / storage target."""

    def post(self, request):
        filename = request.data.get("filename", "upload.bin")
        mime_type = request.data.get("mime_type", "application/octet-stream")
        storage_key = build_storage_key("evidence/pending", filename)
        target = generate_presigned_upload_target(storage_key, mime_type)
        return Response(target, status=201)


class EvidenceViewSet(ModelViewSet):
    queryset = (
        EvidenceRecord.objects.select_related("owner", "current_version")
        .prefetch_related("versions")
        .all()
    )
    serializer_class = EvidenceRecordSerializer
    filterset_fields = ["organization", "source_type", "classification", "status", "owner"]
    search_fields = ["title", "description"]

    @action(detail=True, methods=["post"])
    def versions(self, request, pk=None):
        """Step 2 of two-step API upload: verify object and register immutable EvidenceVersion."""
        evidence = self.get_object()
        storage_key = request.data.get("storage_key", "")
        version = confirm_stored_evidence_version(
            evidence=evidence, storage_key=storage_key, actor=request.user
        )
        return Response(EvidenceVersionSerializer(version).data, status=201)

    @action(detail=True, methods=["post"], url_path="start-review")
    def start_review(self, request, pk=None):
        evidence = self.get_object()
        return execute_idempotent(
            request,
            lambda: (
                200,
                EvidenceRecordSerializer(
                    start_evidence_review(evidence=evidence, actor=request.user)
                ).data,
            ),
        )

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        evidence = self.get_object()
        decision = request.data.get("decision", "")
        comments = request.data.get("comments", "")
        return execute_idempotent(
            request,
            lambda: (
                200,
                EvidenceRecordSerializer(
                    review_evidence(
                        evidence=evidence, actor=request.user, decision=decision, comments=comments
                    )
                ).data,
            ),
        )


router = DefaultRouter()
router.register("", EvidenceViewSet, basename="evidence")

urlpatterns = [
    path("uploads/", EvidenceUploadTicketView.as_view(), name="evidence-upload-ticket"),
    path("", include(router.urls)),
]
