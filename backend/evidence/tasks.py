from celery import shared_task
from django.utils import timezone

from core.services import record_event
from evidence.models import EvidenceRecord


@shared_task
def expire_overdue_evidence() -> int:
    """Periodic job marking accepted evidence past expiry_date as expired."""
    today = timezone.localdate()
    overdue = EvidenceRecord.objects.filter(
        status=EvidenceRecord.Status.ACCEPTED,
        expiry_date__isnull=False,
        expiry_date__lt=today,
    )
    count = 0
    for record in overdue.iterator():
        record.status = EvidenceRecord.Status.EXPIRED
        record.save(update_fields=["status", "updated_at"])
        record_event(
            action="evidence.expired",
            object_type="evidence.EvidenceRecord",
            object_id=record.id,
            before_state={"status": EvidenceRecord.Status.ACCEPTED},
            after_state={
                "status": EvidenceRecord.Status.EXPIRED,
                "expiry_date": str(record.expiry_date),
            },
        )
        count += 1
    return count
