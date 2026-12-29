from django.urls import include, path
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from audits.models import (
    Audit,
    AuditAssignment,
    AuditFinding,
    AuditProgramme,
    AuditQuestion,
    AuditReport,
)
from audits.services.execution import record_observation, record_response, start_audit
from audits.services.independence import declare_independence
from audits.services.planning import (
    approve_plan,
    begin_preparation,
    generate_checklist_from_criteria,
)
from audits.services.review import (
    approve_and_issue_report,
    close_audit,
    generate_report_draft,
    submit_results,
    validate_findings,
)
from core.api.exception_handler import reject_status_field
from core.api.idempotency import execute_idempotent


class AuditProgrammeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditProgramme
        fields = [
            "id",
            "organization",
            "name",
            "period_start",
            "period_end",
            "objectives",
            "owner",
            "status",
        ]


class AuditFindingSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditFinding
        fields = [
            "id",
            "organization",
            "audit",
            "finding_code",
            "requirement",
            "classification",
            "title",
            "description",
            "objective_evidence",
            "owner",
            "status",
        ]
        read_only_fields = ["id", "status"]


class AuditReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditReport
        fields = [
            "id",
            "audit",
            "version",
            "executive_summary",
            "conclusion",
            "status",
            "approved_by",
            "approved_at",
            "is_immutable",
        ]
        read_only_fields = fields


class AuditSerializer(serializers.ModelSerializer):
    findings = AuditFindingSerializer(many=True, read_only=True)
    reports = AuditReportSerializer(many=True, read_only=True)

    class Meta:
        model = Audit
        fields = [
            "id",
            "organization",
            "programme",
            "audit_code",
            "title",
            "scope_summary",
            "lead_auditor",
            "planned_start",
            "planned_end",
            "actual_start",
            "actual_end",
            "status",
            "findings",
            "reports",
        ]
        read_only_fields = ["id", "actual_start", "actual_end", "status"]

    def validate(self, attrs):
        if self.initial_data:
            reject_status_field(self.initial_data)
        return attrs


class AuditProgrammeViewSet(ModelViewSet):
    queryset = AuditProgramme.objects.all()
    serializer_class = AuditProgrammeSerializer


class AuditViewSet(ModelViewSet):
    queryset = (
        Audit.objects.select_related("programme", "lead_auditor")
        .prefetch_related("findings", "reports")
        .all()
    )
    serializer_class = AuditSerializer
    filterset_fields = ["organization", "programme", "status", "lead_auditor"]
    search_fields = ["audit_code", "title", "scope_summary"]

    @action(detail=True, methods=["post"], url_path="approve-plan")
    def approve_plan_action(self, request, pk=None):
        audit = self.get_object()
        return execute_idempotent(
            request,
            lambda: (
                200,
                AuditSerializer(
                    approve_plan(
                        audit=audit, actor=request.user, comment=request.data.get("comment", "")
                    )
                ).data,
            ),
        )

    @action(detail=True, methods=["post"], url_path="begin-preparation")
    def begin_preparation_action(self, request, pk=None):
        audit = self.get_object()
        return execute_idempotent(
            request,
            lambda: (200, AuditSerializer(begin_preparation(audit=audit, actor=request.user)).data),
        )

    @action(detail=True, methods=["post"], url_path="generate-checklist")
    def generate_checklist_action(self, request, pk=None):
        audit = self.get_object()
        checklist = generate_checklist_from_criteria(audit=audit, actor=request.user)
        return execute_idempotent(
            request,
            lambda: (
                201,
                {
                    "id": str(checklist.id),
                    "title": checklist.title,
                    "questions": checklist.questions.count(),
                },
            ),
        )

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        audit = self.get_object()
        return execute_idempotent(
            request,
            lambda: (200, AuditSerializer(start_audit(audit=audit, actor=request.user)).data),
        )

    @action(detail=True, methods=["post"], url_path="declare-independence")
    def declare_independence_action(self, request, pk=None):
        audit = self.get_object()
        assignment = AuditAssignment.objects.get(audit=audit, user=request.user)
        decl = declare_independence(
            assignment=assignment,
            no_conflict_confirmed=bool(request.data.get("no_conflict_confirmed", False)),
            conflict_details=request.data.get("conflict_details", ""),
            compensating_arrangement=request.data.get("compensating_arrangement", ""),
            actor=request.user,
        )
        return execute_idempotent(
            request,
            lambda: (
                200,
                {"id": str(decl.id), "no_conflict_confirmed": decl.no_conflict_confirmed},
            ),
        )

    @action(detail=True, methods=["post"])
    def responses(self, request, pk=None):
        audit = self.get_object()
        question = AuditQuestion.objects.get(pk=request.data["question"])
        resp = record_response(
            audit=audit,
            question=question,
            result=request.data["result"],
            response_notes=request.data.get("response_notes", ""),
            auditor=request.user,
            evidence_version_ids=request.data.get("evidence_versions", []),
        )
        return execute_idempotent(
            request, lambda: (201, {"id": str(resp.id), "result": resp.result})
        )

    @action(detail=True, methods=["post"])
    def observations(self, request, pk=None):
        audit = self.get_object()
        obs = record_observation(
            audit=audit,
            description=request.data["description"],
            classification=request.data.get("classification", "observation"),
            evidence_reference=request.data.get("evidence_reference", ""),
            actor=request.user,
        )
        return execute_idempotent(
            request, lambda: (201, {"id": str(obs.id), "classification": obs.classification})
        )

    @action(detail=True, methods=["post"], url_path="submit-results")
    def submit_results_action(self, request, pk=None):
        audit = self.get_object()
        return execute_idempotent(
            request,
            lambda: (200, AuditSerializer(submit_results(audit=audit, actor=request.user)).data),
        )

    @action(detail=True, methods=["post"], url_path="validate-findings")
    def validate_findings_action(self, request, pk=None):
        audit = self.get_object()
        return execute_idempotent(
            request,
            lambda: (200, AuditSerializer(validate_findings(audit=audit, actor=request.user)).data),
        )

    @action(detail=True, methods=["post"], url_path="generate-report")
    def generate_report_action(self, request, pk=None):
        audit = self.get_object()
        report = generate_report_draft(
            audit=audit,
            actor=request.user,
            executive_summary=request.data.get("executive_summary", ""),
            conclusion=request.data.get("conclusion", ""),
        )
        return execute_idempotent(request, lambda: (201, AuditReportSerializer(report).data))

    @action(detail=True, methods=["post"], url_path="approve-report")
    def approve_report_action(self, request, pk=None):
        audit = self.get_object()
        report = approve_and_issue_report(audit=audit, actor=request.user)
        return execute_idempotent(request, lambda: (200, AuditReportSerializer(report).data))

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        audit = self.get_object()
        return execute_idempotent(
            request,
            lambda: (200, AuditSerializer(close_audit(audit=audit, actor=request.user)).data),
        )


router = DefaultRouter()
router.register("programmes", AuditProgrammeViewSet, basename="audit-programme")
router.register("", AuditViewSet, basename="audit")

urlpatterns = [path("", include(router.urls))]
