from django.urls import path

from processes.views import processes_list_view

urlpatterns = [
    path("", processes_list_view, name="processes-list"),
]
