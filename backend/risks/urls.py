from django.urls import path

from risks.views import risks_list_view

urlpatterns = [
    path("", risks_list_view, name="risks-list"),
]
