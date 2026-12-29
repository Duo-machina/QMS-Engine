from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from core.services import DomainError
from documents.models import Document
from documents.services.lifecycle import (
    approve_document,
    create_new_version,
    publish_document,
    return_for_revision,
    submit_for_review,
    withdraw_document,
)
from organization.models import Organization


@login_required
def documents_list_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        org = Organization.objects.first() or Organization.objects.create(
            name="Default Organization"
        )
        doc = Document.objects.create(
            organization=org,
            document_code=request.POST["document_code"].strip(),
            title=request.POST["title"].strip(),
            document_type=request.POST.get("document_type", Document.DocumentType.PROCEDURE),
            description=request.POST.get("description", ""),
            owner=request.user,
        )
        uploaded = request.FILES.get("file")
        try:
            create_new_version(
                document=doc,
                actor=request.user,
                change_summary="Initial version",
                file_obj=uploaded,
                filename=uploaded.name if uploaded else "",
            )
            messages.success(request, f"Created document {doc.document_code}.")
            return redirect("document-detail", pk=doc.pk)
        except DomainError as exc:
            messages.error(request, exc.message)

    documents = Document.objects.select_related("owner", "current_version").all()
    return render(
        request,
        "modules/documents/list.html",
        {"documents": documents, "doc_types": Document.DocumentType.choices},
    )


@login_required
def document_detail_view(request: HttpRequest, pk) -> HttpResponse:
    doc = get_object_or_404(
        Document.objects.select_related("owner", "current_version").prefetch_related(
            "versions__created_by", "versions__approvals__approver"
        ),
        pk=pk,
    )
    if request.method == "POST":
        action = request.POST.get("action", "")
        comments = request.POST.get("comments", "")
        override_reason = request.POST.get("override_reason", "")
        try:
            if action == "new_version":
                uploaded = request.FILES.get("file")
                create_new_version(
                    document=doc,
                    actor=request.user,
                    change_summary=request.POST.get("change_summary", ""),
                    file_obj=uploaded,
                    filename=uploaded.name if uploaded else "",
                )
                messages.success(request, "New document version created.")
            elif action == "submit":
                submit_for_review(document=doc, actor=request.user)
                messages.success(request, "Submitted for internal review.")
            elif action == "approve":
                approve_document(
                    document=doc,
                    actor=request.user,
                    comments=comments,
                    override_reason=override_reason,
                )
                messages.success(request, "Document approved.")
            elif action == "return":
                return_for_revision(document=doc, actor=request.user, comments=comments)
                messages.info(request, "Returned for revision.")
            elif action == "publish":
                publish_document(document=doc, actor=request.user)
                messages.success(request, "Document published.")
            elif action == "withdraw":
                withdraw_document(document=doc, actor=request.user, reason=comments)
                messages.warning(request, "Document withdrawn.")
        except DomainError as exc:
            messages.error(request, exc.message)
        return redirect("document-detail", pk=doc.pk)

    return render(request, "modules/documents/detail.html", {"document": doc})
