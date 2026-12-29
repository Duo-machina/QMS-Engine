from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from controls.models import Control
from core.services import record_event
from organization.models import Organization


@login_required
def controls_list_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        org = Organization.objects.first() or Organization.objects.create(
            name="Default Organization"
        )
        ctrl = Control.objects.create(
            organization=org,
            code=request.POST["code"].strip(),
            name=request.POST["name"].strip(),
            control_type=request.POST.get("control_type", Control.ControlType.PREVENTIVE),
            description=request.POST.get("description", ""),
            owner=request.user,
        )
        record_event(
            action="controls.created",
            object_type="controls.Control",
            object_id=ctrl.id,
            actor=request.user,
        )
        messages.success(request, f"Created control {ctrl.code}.")
        return redirect("controls-list")

    controls = (
        Control.objects.select_related("owner")
        .prefetch_related("requirement_mappings__requirement")
        .all()
    )
    return render(
        request,
        "modules/controls/list.html",
        {"controls": controls, "control_types": Control.ControlType.choices},
    )
