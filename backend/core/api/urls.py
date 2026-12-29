from django.urls import include, path

urlpatterns = [
    path("identity/", include("identity.api.urls")),
    path("organization/", include("organization.api.urls")),
    path("frameworks/", include("frameworks.api.urls")),
    path("documents/", include("documents.api.urls")),
    path("evidence/", include("evidence.api.urls")),
    path("processes/", include("processes.api.urls")),
    path("controls/", include("controls.api.urls")),
    path("risks/", include("risks.api.urls")),
    path("assessments/", include("assessments.api.urls")),
    path("audits/", include("audits.api.urls")),
]
