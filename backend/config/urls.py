from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from core.health import healthz
from core.views import dashboard_view

urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("admin/", admin.site.urls),
    # OpenAPI 3
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="api-docs"),
    # Versioned REST API
    path("api/v1/", include("core.api.urls")),
    # Server-rendered UI (Django templates + HTMX)
    path("", dashboard_view, name="dashboard"),
    path("", include("identity.urls")),
    path("organization/", include("organization.urls")),
    path("frameworks/", include("frameworks.urls")),
    path("documents/", include("documents.urls")),
    path("evidence/", include("evidence.urls")),
    path("processes/", include("processes.urls")),
    path("controls/", include("controls.urls")),
    path("risks/", include("risks.urls")),
    path("assessments/", include("assessments.urls")),
    path("audits/", include("audits.urls")),
]
