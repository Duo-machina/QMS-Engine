from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from core.services import record_event
from organization.models import Organization
from risks.models import Opportunity, Risk


@login_required
def risks_list_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        org = Organization.objects.first() or Organization.objects.create(
            name="Default Organization"
        )
        if request.POST.get("kind") == "opportunity":
            opp = Opportunity.objects.create(
                organization=org,
                code=request.POST["code"].strip(),
                title=request.POST["title"].strip(),
                description=request.POST.get("description", ""),
                expected_benefit=request.POST.get("expected_benefit", ""),
                category=request.POST.get("category", Risk.Category.QUALITY),
                owner=request.user,
            )
            record_event(
                action="risks.opportunity_created",
                object_type="risks.Opportunity",
                object_id=opp.id,
                actor=request.user,
            )
            messages.success(request, f"Created opportunity {opp.code}.")
        else:
            risk = Risk.objects.create(
                organization=org,
                code=request.POST["code"].strip(),
                title=request.POST["title"].strip(),
                description=request.POST.get("description", ""),
                category=request.POST.get("category", Risk.Category.QUALITY),
                owner=request.user,
            )
            record_event(
                action="risks.created",
                object_type="risks.Risk",
                object_id=risk.id,
                actor=request.user,
            )
            messages.success(request, f"Created risk {risk.code}.")
        return redirect("risks-list")

    risks = Risk.objects.select_related("owner", "process").prefetch_related("assessments").all()
    opportunities = Opportunity.objects.select_related("owner").all()
    return render(
        request,
        "modules/risks/list.html",
        {
            "risks": risks,
            "opportunities": opportunities,
            "categories": Risk.Category.choices,
        },
    )
