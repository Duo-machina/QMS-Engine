from celery import shared_task
from django.utils import timezone

from organization.models import OrganizationProfile

from ai.services import draft_policy_with_groq, AIClientError
from .models import PolicyDocument


@shared_task(bind=True)
def generate_policy_document_task(self, policy_document_id):
    document = PolicyDocument.objects.select_related('template').get(pk=policy_document_id)
    profile = OrganizationProfile.objects.first()
    profile_text = ''
    if profile:
        profile_text = f"Goals: {profile.certification_goals}; Scope: {profile.scope}; Exclusions: {profile.exclusions}"

    control_titles = []
    if document.template_id:
        control_titles = list(document.template.controls.values_list('title', flat=True)[:25])

    try:
        draft = draft_policy_with_groq(
            document.title,
            document.document_type,
            document.template.outline if document.template else [],
            profile_text,
            control_titles,
        )
        document.content = draft['content']
        document.generated_by_ai = True
        document.generation_prompt = document.generation_prompt or (document.template.prompt if document.template else '')
        document.status = 'in_review' if document.status == 'draft' else document.status
        document.updated_at = timezone.now()
        document.save(update_fields=['content', 'generated_by_ai', 'generation_prompt', 'status', 'updated_at'])
        return {'policy_document_id': document.id, 'provider': draft['provider']}
    except AIClientError:
        raise
