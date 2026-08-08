from celery import shared_task
from django.utils import timezone

from framework.models import Control
from evidence.models import Evidence
from organization.models import OrganizationProfile

from .models import AssessmentRun, ControlAssessment, AssessmentEvidence
from ai.services import score_control_with_groq, build_text_fingerprint, embed_text, AIClientError


def _evidence_payload():
    evidence_rows = (
        Evidence.objects.select_related('uploaded_by')
        .order_by('-created_at')[:100]
    )
    return [
        {
            'id': evidence.id,
            'title': evidence.title,
            'description': evidence.description,
            'type': evidence.evidence_type,
            'status': evidence.status,
        }
        for evidence in evidence_rows
    ]


@shared_task(bind=True)
def run_assessment_task(self, assessment_run_id):
    run = AssessmentRun.objects.select_related('framework').get(pk=assessment_run_id)
    run.status = 'running'
    run.started_at = timezone.now()
    run.model_name = run.model_name or 'groq:'  # keep provenance visible
    run.save(update_fields=['status', 'started_at', 'model_name', 'updated_at'])

    profile = OrganizationProfile.objects.first()
    profile_text = ''
    if profile:
        profile_text = f"Goals: {profile.certification_goals}; Scope: {profile.scope}; Exclusions: {profile.exclusions}"

    evidence_payload = _evidence_payload()
    controls = Control.objects.filter(framework=run.framework).select_related('framework')
    total_score = 0
    scored_controls = 0

    try:
        for control in controls:
            result = score_control_with_groq(control, evidence_payload, profile_text=profile_text)
            matched_indices = result.get('matched_evidence_indices') or []
            assessment = ControlAssessment.objects.create(
                assessment_run=run,
                control=control,
                status=result.get('status', 'not_assessed'),
                score=int(result.get('score') or 0),
                confidence=int(result.get('confidence') or 0),
                rationale=result.get('rationale', '')[:4000],
                recommendation=result.get('recommendation', '')[:4000],
            )

            for index in matched_indices:
                if not isinstance(index, int) or index < 0 or index >= len(evidence_payload):
                    continue
                evidence_id = evidence_payload[index]['id']
                evidence = Evidence.objects.filter(pk=evidence_id).first()
                if evidence:
                    AssessmentEvidence.objects.create(
                        control_assessment=assessment,
                        evidence=evidence,
                        matched_text=evidence.description[:2000],
                        relevance_score=assessment.confidence,
                    )

            total_score += assessment.score
            scored_controls += 1

        run.overall_score = round(total_score / scored_controls, 2) if scored_controls else 0
        run.status = 'completed'
        run.completed_at = timezone.now()
        run.error_message = ''
        run.save(update_fields=['overall_score', 'status', 'completed_at', 'error_message', 'updated_at'])
        return {'assessment_run_id': run.id, 'overall_score': float(run.overall_score or 0)}
    except AIClientError as exc:
        run.status = 'failed'
        run.error_message = str(exc)
        run.completed_at = timezone.now()
        run.save(update_fields=['status', 'error_message', 'completed_at', 'updated_at'])
        raise


