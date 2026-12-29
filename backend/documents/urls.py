from django.urls import path

from documents.views import document_detail_view, documents_list_view

urlpatterns = [
    path("", documents_list_view, name="documents-list"),
    path("<uuid:pk>/", document_detail_view, name="document-detail"),
]
