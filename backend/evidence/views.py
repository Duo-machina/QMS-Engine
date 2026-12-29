from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from controls.models import Control
from core.services import DomainError
from evidence.models import (
    ControlEvidenceLink,
    EvidenceRecord,
    EvidenceVersion,
    RequirementEvidenceLink,
)
from evidence.services.lifecycle import (
    create_evidence_version_from_upload,
    log_evidence_access,
    review_evidence,
    start_evidence_review,
)
from frameworks.models import Requirement
from organization.models import Organization


@login_required
def evidence_list_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        org = Organization.objects.first() or Organization.objects.create(
            name="Default Organization"
        )
        uploaded = request.FILES.get("file")
        if not uploaded:
            messages.error(request, "Please attach a file for the initial evidence version.")
            return redirect("evidence-list")
        record = EvidenceRecord.objects.create(
            organization=org,
            title=request.POST["title"].strip(),
            description=request.POST.get("description", ""),
            source_type=request.POST.get("source_type", EvidenceRecord.SourceType.MANUAL_UPLOAD),
            classification=request.POST.get(
                "classification", EvidenceRecord.Classification.INTERNAL
            ),
            expiry_date=request.POST.get("expiry_date") or None,
            owner=request.user,
        )
        try:
            create_evidence_version_from_upload(
                evidence=record, file_obj=uploaded, actor=request.user
            )
            messages.success(request, f"Uploaded evidence '{record.title}'.")
            return redirect("evidence-detail", pk=record.pk)
        except DomainError as exc:
            record.delete()
            messages.error(request, exc.message)

    records = EvidenceRecord.objects.select_related("owner", "current_version").all()
    return render(
        request,
        "modules/evidence/list.html",
        {
            "records": records,
            "source_types": EvidenceRecord.SourceType.choices,
            "classifications": EvidenceRecord.Classification.choices,
        },
    )


@login_required
def evidence_detail_view(request: HttpRequest, pk) -> HttpResponse:
    record = get_object_or_404(
        EvidenceRecord.objects.select_related("owner", "current_version").prefetch_related(
            "versions__uploaded_by",
            "versions__reviews__reviewer",
            "versions__requirement_links__requirement__edition__framework",
            "versions__control_links__control",
            "versions__access_logs__user",
        ),
        pk=pk,
    )
    if request.method == "POST":
        action = request.POST.get("action", "")
        try:
            if action == "new_version":
                uploaded = request.FILES.get("file")
                if not uploaded:
                    raise DomainError("Please select a file.")
                create_evidence_version_from_upload(
                    evidence=record, file_obj=uploaded, actor=request.user
                )
                messages.success(request, "New evidence version uploaded.")
            elif action == "start_review":
                start_evidence_review(evidence=record, actor=request.user)
                messages.info(request, "Evidence moved to under review.")
            elif action in {"accept", "reject"}:
                review_evidence(
                    evidence=record,
                    actor=request.user,
                    decision="accepted" if action == "accept" else "rejected",
                    comments=request.POST.get("comments", ""),
                )
                messages.success(request, f"Evidence marked as {action}ed.")
            elif action == "link_requirement" and record.current_version:
                req = get_object_or_404(Requirement, pk=request.POST["requirement_id"])
                RequirementEvidenceLink.objects.get_or_create(
                    evidence_version=record.current_version,
                    requirement=req,
                    defaults={"created_by": request.user},
                )
                messages.success(request, f"Linked to requirement {req.requirement_code}.")
            elif action == "link_control" and record.current_version:
                ctrl = get_object_or_404(Control, pk=request.POST["control_id"])
                ControlEvidenceLink.objects.get_or_create(
                    evidence_version=record.current_version,
                    control=ctrl,
                    defaults={"created_by": request.user},
                )
                messages.success(request, f"Linked to control {ctrl.code}.")
        except DomainError as exc:
            messages.error(request, exc.message)
        return redirect("evidence-detail", pk=record.pk)

    return render(
        request,
        "modules/evidence/detail.html",
        {
            "record": record,
            "requirements": Requirement.objects.select_related("edition__framework").all()[:200],
            "controls": Control.objects.all()[:200],
        },
    )


@login_required
def evidence_version_download_view(request: HttpRequest, version_id) -> HttpResponse:
    version = get_object_or_404(EvidenceVersion, pk=version_id)
    if not default_storage.exists(version.storage_key):
        raise Http404("Evidence file not found in storage.")
    log_evidence_access(version=version, user=request.user, action="download")
    handle = default_storage.open(version.storage_key, "rb")
    return FileResponse(handle, as_attachment=True, filename=version.original_filename)
