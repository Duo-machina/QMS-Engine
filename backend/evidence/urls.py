from django.urls import path

from evidence.views import evidence_detail_view, evidence_list_view, evidence_version_download_view

urlpatterns = [
    path("", evidence_list_view, name="evidence-list"),
    path("<uuid:pk>/", evidence_detail_view, name="evidence-detail"),
    path(
        "versions/<uuid:version_id>/download/",
        evidence_version_download_view,
        name="evidence-version-download",
    ),
]
