from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils import timezone

from audits.models import Audit, AuditFinding
from core.models import AuditEvent
from documents.models import Document
from evidence.models import EvidenceRecord
from frameworks.models import FrameworkInstallation
from risks.models import Risk


@login_required
def dashboard_view(request: HttpRequest) -> HttpResponse:
    """Operational overview powered by real domain records (no arbitrary compliance %)."""
    today = timezone.localdate()

    upcoming_audits = Audit.objects.filter(
        status__in=[Audit.Status.PLANNED, Audit.Status.IN_PREPARATION]
    ).order_by("planned_start")[:6]
    active_audits = Audit.objects.filter(
        status__in=[
            Audit.Status.IN_PROGRESS,
            Audit.Status.FINDINGS_REVIEW,
            Audit.Status.REPORT_REVIEW,
        ]
    ).order_by("planned_start")[:6]

    open_findings_by_class = list(
        AuditFinding.objects.exclude(status=AuditFinding.Status.VALIDATED)
        .values("classification")
        .annotate(total=Count("id"))
        .order_by("classification")
    )

    counts = {
        "installed_frameworks": FrameworkInstallation.objects.filter(
            status=FrameworkInstallation.Status.ACTIVE
        ).count(),
        "documents_in_review": Document.objects.filter(
            status=Document.Status.INTERNAL_REVIEW
        ).count(),
        "evidence_pending_review": EvidenceRecord.objects.filter(
            status__in=[EvidenceRecord.Status.SUBMITTED, EvidenceRecord.Status.UNDER_REVIEW]
        ).count(),
        "evidence_expiring_soon": EvidenceRecord.objects.filter(
            status=EvidenceRecord.Status.ACCEPTED,
            expiry_date__isnull=False,
            expiry_date__lte=today + timezone.timedelta(days=30),
        ).count(),
        "open_risks": Risk.objects.exclude(status=Risk.Status.CLOSED).count(),
        "audits_in_progress": Audit.objects.filter(status=Audit.Status.IN_PROGRESS).count(),
        "open_findings": AuditFinding.objects.count(),
    }

    recent_events = AuditEvent.objects.select_related("actor")[:10]

    return render(
        request,
        "dashboard/overview.html",
        {
            "counts": counts,
            "upcoming_audits": upcoming_audits,
            "active_audits": active_audits,
            "open_findings_by_class": open_findings_by_class,
            "recent_events": recent_events,
        },
    )
