from django.urls import path

from controls.views import controls_list_view

urlpatterns = [
    path("", controls_list_view, name="controls-list"),
]
