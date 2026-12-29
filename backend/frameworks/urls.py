from django.urls import path

from frameworks.views import edition_detail_view, frameworks_list_view, requirement_detail_view

urlpatterns = [
    path("", frameworks_list_view, name="frameworks-list"),
    path("editions/<uuid:pk>/", edition_detail_view, name="framework-edition-detail"),
    path("requirements/<uuid:pk>/", requirement_detail_view, name="requirement-detail"),
]
