from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from core.services import record_event
from identity.models import Role, User
from identity.permissions import user_is_admin
from identity.services import record_failed_login, record_successful_login


def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        candidate = User.objects.filter(email__iexact=email).first()

        if candidate and candidate.is_locked:
            messages.error(
                request, "Account is temporarily locked due to repeated failed attempts."
            )
            return render(request, "identity/login.html", status=423)

        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            record_successful_login(user)
            return redirect(request.GET.get("next") or "dashboard")

        if candidate:
            record_failed_login(candidate)
        messages.error(request, "Invalid email address or password.")
        return render(request, "identity/login.html", status=401)

    return render(request, "identity/login.html")


@login_required
def logout_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        record_event(
            action="identity.logout",
            object_type="identity.User",
            object_id=request.user.id,
            actor=request.user,
        )
        logout(request)
    return redirect("login")


@login_required
def users_list_view(request: HttpRequest) -> HttpResponse:
    users = User.objects.prefetch_related("user_roles__role").all()
    roles = Role.objects.all()
    return render(
        request,
        "identity/users_list.html",
        {"users": users, "roles": roles, "can_admin": user_is_admin(request.user)},
    )
