from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from core.services import record_event
from organization.models import Organization
from processes.models import Process


@login_required
def processes_list_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        org = Organization.objects.first() or Organization.objects.create(
            name="Default Organization"
        )
        proc = Process.objects.create(
            organization=org,
            code=request.POST["code"].strip(),
            name=request.POST["name"].strip(),
            owner=request.user,
            purpose=request.POST.get("purpose", ""),
            inputs=request.POST.get("inputs", ""),
            outputs=request.POST.get("outputs", ""),
        )
        record_event(
            action="processes.created",
            object_type="processes.Process",
            object_id=proc.id,
            actor=request.user,
        )
        messages.success(request, f"Created process {proc.code}.")
        return redirect("processes-list")

    processes = Process.objects.select_related("owner", "department").all()
    return render(request, "modules/processes/list.html", {"processes": processes})
