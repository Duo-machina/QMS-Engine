from django.urls import path

from audits.views import audit_workspace_view, audits_list_view

urlpatterns = [
    path("", audits_list_view, name="audits-list"),
    path("<uuid:pk>/", audit_workspace_view, name="audit-workspace"),
]
