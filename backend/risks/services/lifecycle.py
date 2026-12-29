from __future__ import annotations

from django.db import transaction

from core.services import DomainValidationError, InvalidStateTransition, record_event
from risks.models import Risk, RiskAssessment, RiskMethodology, RiskTreatment


def assess_risk(
    *,
    risk: Risk,
    methodology: RiskMethodology,
    likelihood: int,
    impact: int,
    actor,
    assessment_type: str = RiskAssessment.AssessmentType.INHERENT,
    notes: str = "",
) -> RiskAssessment:
    if not (1 <= likelihood <= methodology.likelihood_max):
        raise DomainValidationError(
            f"Likelihood must be between 1 and {methodology.likelihood_max}."
        )
    if not (1 <= impact <= methodology.impact_max):
        raise DomainValidationError(f"Impact must be between 1 and {methodology.impact_max}.")

    with transaction.atomic():
        assessment = RiskAssessment.objects.create(
            risk=risk,
            methodology=methodology,
            assessment_type=assessment_type,
            likelihood=likelihood,
            impact=impact,
            assessed_by=actor,
            notes=notes,
        )
        before = {"status": risk.status}
        if risk.status in {Risk.Status.IDENTIFIED, Risk.Status.MONITORING}:
            risk.status = Risk.Status.ASSESSED
            risk.save(update_fields=["status", "updated_at"])
        record_event(
            action="risks.assessed",
            object_type="risks.Risk",
            object_id=risk.id,
            actor=actor,
            before_state=before,
            after_state={"status": risk.status, "score": assessment.score, "type": assessment_type},
        )
    return assessment


def plan_treatment(
    *,
    risk: Risk,
    treatment_type: str,
    plan: str,
    owner,
    actor,
    due_date=None,
) -> RiskTreatment:
    if risk.status not in {
        Risk.Status.ASSESSED,
        Risk.Status.TREATMENT_PLANNED,
        Risk.Status.TREATMENT_IN_PROGRESS,
    }:
        raise InvalidStateTransition(
            "Risk must be assessed before planning treatment.",
            details={"current_state": risk.status, "requested_action": "plan_treatment"},
        )
    with transaction.atomic():
        treatment = RiskTreatment.objects.create(
            risk=risk,
            treatment_type=treatment_type,
            plan=plan,
            owner=owner,
            due_date=due_date,
        )
        before = {"status": risk.status}
        risk.status = Risk.Status.TREATMENT_PLANNED
        risk.save(update_fields=["status", "updated_at"])
        record_event(
            action="risks.treatment_planned",
            object_type="risks.Risk",
            object_id=risk.id,
            actor=actor,
            before_state=before,
            after_state={"status": risk.status, "treatment_type": treatment_type},
        )
    return treatment


def close_risk(*, risk: Risk, actor, rationale: str) -> Risk:
    if not rationale.strip():
        raise DomainValidationError("A rationale is required to close a risk.")
    with transaction.atomic():
        before = {"status": risk.status}
        risk.status = Risk.Status.CLOSED
        risk.closure_rationale = rationale
        risk.save(update_fields=["status", "closure_rationale", "updated_at"])
        record_event(
            action="risks.closed",
            object_type="risks.Risk",
            object_id=risk.id,
            actor=actor,
            reason=rationale,
            before_state=before,
            after_state={"status": risk.status},
        )
    return risk
