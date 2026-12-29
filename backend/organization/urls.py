from django.urls import path

from organization.views import organization_overview_view

urlpatterns = [
    path("", organization_overview_view, name="organization-overview"),
]
