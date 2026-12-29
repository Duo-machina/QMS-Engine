from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from frameworks.models import Framework, FrameworkEdition, Requirement


@login_required
def frameworks_list_view(request: HttpRequest) -> HttpResponse:
    frameworks = Framework.objects.prefetch_related("editions__installations").all()
    return render(request, "modules/frameworks/list.html", {"frameworks": frameworks})


@login_required
def edition_detail_view(request: HttpRequest, pk) -> HttpResponse:
    edition = get_object_or_404(FrameworkEdition.objects.select_related("framework"), pk=pk)
    top_clauses = (
        edition.clauses.filter(parent__isnull=True)
        .prefetch_related(
            "requirements", "children__requirements", "children__children__requirements"
        )
        .order_by("sequence")
    )
    return render(
        request,
        "modules/frameworks/edition_detail.html",
        {"edition": edition, "top_clauses": top_clauses},
    )


@login_required
def requirement_detail_view(request: HttpRequest, pk) -> HttpResponse:
    req = get_object_or_404(
        Requirement.objects.select_related("edition__framework", "clause").prefetch_related(
            "guidance_references",
            "question_templates",
            "outgoing_relationships__target_requirement__edition__framework",
            "incoming_relationships__source_requirement__edition__framework",
            "control_mappings__control",
            "evidence_links__evidence_version__evidence",
        ),
        pk=pk,
    )
    return render(request, "modules/frameworks/requirement_detail.html", {"requirement": req})
