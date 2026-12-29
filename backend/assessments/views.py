from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from assessments.models import ReadinessAssessment


@login_required
def assessments_list_view(request: HttpRequest) -> HttpResponse:
    assessments = ReadinessAssessment.objects.select_related(
        "framework_edition__framework", "owner"
    ).all()
    return render(request, "modules/assessments/list.html", {"assessments": assessments})
