from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from organization.models import Department, Location, Membership, Organization, Team


@login_required
def organization_overview_view(request: HttpRequest) -> HttpResponse:
    org = Organization.objects.first()
    departments = Department.objects.select_related("parent").all()
    locations = Location.objects.all()
    teams = Team.objects.select_related("department").all()
    memberships = Membership.objects.select_related("user", "department", "team").all()[:50]
    return render(
        request,
        "modules/organization/overview.html",
        {
            "org": org,
            "departments": departments,
            "locations": locations,
            "teams": teams,
            "memberships": memberships,
        },
    )
