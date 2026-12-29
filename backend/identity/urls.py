from django.urls import path

from identity.views import login_view, logout_view, users_list_view

urlpatterns = [
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("users/", users_list_view, name="users-list"),
]
