from django.urls import path

from assessments.views import assessments_list_view

urlpatterns = [
    path("", assessments_list_view, name="assessments-list"),
]
