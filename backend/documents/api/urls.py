from django.urls import include, path
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from core.api.exception_handler import reject_status_field
from core.api.idempotency import execute_idempotent
from documents.models import Document, DocumentVersion
from documents.services.lifecycle import (
    approve_document,
    publish_document,
    return_for_revision,
    submit_for_review,
    withdraw_document,
)


class DocumentVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentVersion
        fields = [
            "id",
            "version_number",
            "storage_key",
            "checksum_sha256",
            "mime_type",
            "size_bytes",
            "original_filename",
            "change_summary",
            "is_locked",
            "created_by",
            "created_at",
        ]
        read_only_fields = fields


class DocumentSerializer(serializers.ModelSerializer):
    versions = DocumentVersionSerializer(many=True, read_only=True)

    class Meta:
        model = Document
        fields = [
            "id",
            "organization",
            "document_code",
            "title",
            "document_type",
            "description",
            "owner",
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


class DocumentViewSet(ModelViewSet):
    queryset = (
        Document.objects.select_related("owner", "current_version")
        .prefetch_related("versions")
        .all()
    )
    serializer_class = DocumentSerializer
    filterset_fields = ["organization", "document_type", "status", "owner"]
    search_fields = ["document_code", "title"]

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        doc = self.get_object()
        return execute_idempotent(
            request,
            lambda: (
                200,
                DocumentSerializer(submit_for_review(document=doc, actor=request.user)).data,
            ),
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        doc = self.get_object()
        comments = request.data.get("comments", "")
        override_reason = request.data.get("override_reason", "")
        return execute_idempotent(
            request,
            lambda: (
                200,
                DocumentSerializer(
                    approve_document(
                        document=doc,
                        actor=request.user,
                        comments=comments,
                        override_reason=override_reason,
                    )
                ).data,
            ),
        )

    @action(detail=True, methods=["post"], url_path="return")
    def return_doc(self, request, pk=None):
        doc = self.get_object()
        comments = request.data.get("comments", "")
        return execute_idempotent(
            request,
            lambda: (
                200,
                DocumentSerializer(
                    return_for_revision(document=doc, actor=request.user, comments=comments)
                ).data,
            ),
        )

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        doc = self.get_object()
        return execute_idempotent(
            request,
            lambda: (
                200,
                DocumentSerializer(publish_document(document=doc, actor=request.user)).data,
            ),
        )

    @action(detail=True, methods=["post"])
    def withdraw(self, request, pk=None):
        doc = self.get_object()
        reason = request.data.get("reason", "")
        return execute_idempotent(
            request,
            lambda: (
                200,
                DocumentSerializer(
                    withdraw_document(document=doc, actor=request.user, reason=reason)
                ).data,
            ),
        )


router = DefaultRouter()
router.register("", DocumentViewSet, basename="document")

urlpatterns = [path("", include(router.urls))]
