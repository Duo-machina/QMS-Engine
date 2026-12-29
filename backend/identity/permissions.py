from __future__ import annotations

from django.db.models import Q
from django.utils import timezone
from rest_framework.permissions import BasePermission

from identity.models import SystemRoleCode, UserRole


def user_has_role(user, role_codes: set[str] | list[str] | tuple[str, ...]) -> bool:
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True
    today = timezone.localdate()
    return (
        UserRole.objects.filter(
            user=user,
            role__code__in=role_codes,
            effective_from__lte=today,
        )
        .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=today))
        .exists()
    )


def user_is_admin(user) -> bool:
    return user_has_role(user, {SystemRoleCode.SYSTEM_ADMIN, SystemRoleCode.IMS_MANAGER})


def user_can_manage_documents(user) -> bool:
    return user_has_role(
        user,
        {
            SystemRoleCode.SYSTEM_ADMIN,
            SystemRoleCode.IMS_MANAGER,
            SystemRoleCode.DOCUMENT_CONTROLLER,
            SystemRoleCode.QUALITY_MANAGER,
            SystemRoleCode.INFOSEC_MANAGER,
            SystemRoleCode.ENV_MANAGER,
        },
    )


def user_can_audit(user) -> bool:
    return user_has_role(
        user,
        {
            SystemRoleCode.SYSTEM_ADMIN,
            SystemRoleCode.IMS_MANAGER,
            SystemRoleCode.INTERNAL_AUDITOR,
            SystemRoleCode.LEAD_AUDITOR,
        },
    )


class HasAnyRole(BasePermission):
    """DRF permission checking composable QMS Engine roles."""

    required_roles: set[str] = set()

    def has_permission(self, request, view) -> bool:
        roles = getattr(view, "required_roles", self.required_roles)
        if not roles:
            return bool(request.user and request.user.is_authenticated)
        return user_has_role(request.user, roles)


class IsAdminOrIMSManager(HasAnyRole):
    required_roles = {SystemRoleCode.SYSTEM_ADMIN, SystemRoleCode.IMS_MANAGER}
