from celery import shared_task
from django.utils import timezone

from ai.services import classify_monitoring_event
from .models import MonitoringEvent


@shared_task(bind=True)
def triage_monitoring_event_task(self, event_id):
    event = MonitoringEvent.objects.select_related('source', 'rule').get(pk=event_id)
    labels = ['policy gap', 'access issue', 'asset exposure', 'inactive account', 'certificate expiry', 'other']
    result = classify_monitoring_event(event.description or event.title, labels)
    best_label = labels[0]
    if result.get('labels'):
        best_label = result['labels'][0]

    event.status = 'triaged'
    event.updated_at = timezone.now()
    event.save(update_fields=['status', 'updated_at'])

    if event.rule and event.rule.create_finding:
        from findings.models import Finding

        finding = Finding.objects.create(
            audit=None,
            severity=event.severity,
            description=f"{event.title}\n\n{event.description}\n\nTriage label: {best_label}",
            clause_reference=event.rule.control.code if event.rule.control else '',
        )
        event.finding = finding
        event.save(update_fields=['finding', 'updated_at'])

    return {'event_id': event.id, 'label': best_label, 'provider': result.get('provider', 'huggingface')}
