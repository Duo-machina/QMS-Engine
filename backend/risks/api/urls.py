from django.urls import include, path
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from core.api.exception_handler import reject_status_field
from core.api.idempotency import execute_idempotent
from risks.models import Opportunity, Risk, RiskAssessment, RiskMethodology, RiskTreatment
from risks.services.lifecycle import assess_risk, close_risk, plan_treatment


class RiskMethodologySerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskMethodology
        fields = [
            "id",
            "organization",
            "name",
            "framework_area",
            "likelihood_max",
            "impact_max",
            "thresholds",
            "version",
        ]


class RiskAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskAssessment
        fields = [
            "id",
            "risk",
            "methodology",
            "assessment_type",
            "likelihood",
            "impact",
            "score",
            "assessed_by",
            "assessed_at",
            "notes",
        ]
        read_only_fields = ["id", "score", "assessed_at"]


class RiskTreatmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskTreatment
        fields = ["id", "risk", "treatment_type", "plan", "owner", "due_date", "status"]


class RiskSerializer(serializers.ModelSerializer):
    assessments = RiskAssessmentSerializer(many=True, read_only=True)
    treatments = RiskTreatmentSerializer(many=True, read_only=True)

    class Meta:
        model = Risk
        fields = [
            "id",
            "organization",
            "code",
            "title",
            "description",
            "category",
            "process",
            "owner",
            "status",
            "closure_rationale",
            "assessments",
            "treatments",
        ]
        read_only_fields = ["id", "status", "closure_rationale"]

    def validate(self, attrs):
        if self.initial_data:
            reject_status_field(self.initial_data)
        return attrs


class OpportunitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Opportunity
        fields = [
            "id",
            "organization",
            "code",
            "title",
            "description",
            "expected_benefit",
            "category",
            "owner",
            "status",
        ]


class RiskMethodologyViewSet(ModelViewSet):
    queryset = RiskMethodology.objects.all()
    serializer_class = RiskMethodologySerializer


class RiskViewSet(ModelViewSet):
    queryset = (
        Risk.objects.select_related("owner", "process")
        .prefetch_related("assessments", "treatments")
        .all()
    )
    serializer_class = RiskSerializer
    filterset_fields = ["organization", "category", "status", "owner"]
    search_fields = ["code", "title", "description"]

    @action(detail=True, methods=["post"])
    def assess(self, request, pk=None):
        risk = self.get_object()
        methodology = RiskMethodology.objects.get(pk=request.data["methodology"])
        assessment = assess_risk(
            risk=risk,
            methodology=methodology,
            likelihood=int(request.data["likelihood"]),
            impact=int(request.data["impact"]),
            actor=request.user,
            assessment_type=request.data.get(
                "assessment_type", RiskAssessment.AssessmentType.INHERENT
            ),
            notes=request.data.get("notes", ""),
        )
        return execute_idempotent(request, lambda: (201, RiskAssessmentSerializer(assessment).data))

    @action(detail=True, methods=["post"])
    def treat(self, request, pk=None):
        risk = self.get_object()
        treatment = plan_treatment(
            risk=risk,
            treatment_type=request.data["treatment_type"],
            plan=request.data["plan"],
            owner=request.user,
            actor=request.user,
            due_date=request.data.get("due_date") or None,
        )
        return execute_idempotent(request, lambda: (201, RiskTreatmentSerializer(treatment).data))

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        risk = self.get_object()
        rationale = request.data.get("rationale", "")
        return execute_idempotent(
            request,
            lambda: (
                200,
                RiskSerializer(close_risk(risk=risk, actor=request.user, rationale=rationale)).data,
            ),
        )


class OpportunityViewSet(ModelViewSet):
    queryset = Opportunity.objects.select_related("owner").all()
    serializer_class = OpportunitySerializer


router = DefaultRouter()
router.register("methodologies", RiskMethodologyViewSet, basename="risk-methodology")
router.register("opportunities", OpportunityViewSet, basename="opportunity")
router.register("", RiskViewSet, basename="risk")

urlpatterns = [path("", include(router.urls))]
