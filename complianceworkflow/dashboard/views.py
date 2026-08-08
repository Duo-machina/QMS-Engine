from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from framework.models import Framework, Control
from evidence.models import Evidence
from audit.models import Audit
from findings.models import Finding
from capa.models import CAPA

def dashboard_home(request):
    # Summary statistics

    # Summary statistics
    frameworks_count = Framework.objects.count()
    controls_count = Control.objects.count()
    evidence_count = Evidence.objects.count()
    audits_count = Audit.objects.count()
    findings_count = Finding.objects.count()
    capas_count = CAPA.objects.count()


    # Recent activity (simplified)
    recent_findings = Finding.objects.order_by('-created_at')[:5]
    recent_capas = CAPA.objects.order_by('-created_at')[:5]


    context = {
        'stats': {
            'frameworks': frameworks_count,
            'controls': controls_count,
            'evidence': evidence_count,
            'audits': audits_count,
            'findings': findings_count,
            'capas': capas_count,
        },
        'recent_findings': recent_findings,
        'recent_capas': recent_capas,
    }
    return render(request, 'dashboard/home.html', context)


def public_frameworks(request):
    """
    Publicly list compliance frameworks, their clauses, and controls.
    """
    frameworks = Framework.objects.prefetch_related('clauses', 'controls').all()
    return render(request, 'dashboard/public_frameworks.html', {'frameworks': frameworks})


def public_evidence(request):
    """
    Publicly list approved evidence and policies.
    """
    evidence = Evidence.objects.filter(status='approved')
    return render(request, 'dashboard/public_evidence.html', {'evidence': evidence})


def public_audits(request):
    """
    Publicly list completed audit logs.
    """
    audits = Audit.objects.filter(status='completed')
    return render(request, 'dashboard/public_audits.html', {'audits': audits})
