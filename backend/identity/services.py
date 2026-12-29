from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from core.models import AuditEvent
from core.services import record_event
from identity.models import Role, SystemRoleCode, User, UserRole

ROLE_DESCRIPTIONS: dict[str, str] = {
    SystemRoleCode.SYSTEM_ADMIN: "Deployment, user, and role administration.",
    SystemRoleCode.IMS_MANAGER: "Integrated management system coordination across standards.",
    SystemRoleCode.QUALITY_MANAGER: "Quality management system (ISO 9001) oversight.",
    SystemRoleCode.INFOSEC_MANAGER: "Information security management system (ISO 27001) oversight.",
    SystemRoleCode.ENV_MANAGER: "Environmental management system (ISO 14001) oversight.",
    SystemRoleCode.INTERNAL_AUDITOR: "Internal audit execution, sampling, and evidence collection.",
    SystemRoleCode.LEAD_AUDITOR: "Audit team leadership and audit report approval.",
    SystemRoleCode.PROCESS_OWNER: "Process, control, and risk ownership.",
    SystemRoleCode.DOCUMENT_CONTROLLER: "Controlled document review, approval, and publication.",
    SystemRoleCode.CAPA_OWNER: "Corrective and preventive action execution.",
    SystemRoleCode.MANAGEMENT_REVIEWER: "Management review participation and decisions.",
    SystemRoleCode.OBSERVER: "Authorized read-only access.",
}


def seed_system_roles() -> list[Role]:
    roles: list[Role] = []
    for code, name in SystemRoleCode.choices:
        role, _ = Role.objects.update_or_create(
            code=code,
            defaults={
                "name": name,
                "description": ROLE_DESCRIPTIONS.get(code, ""),
                "system_role": True,
            },
        )
        roles.append(role)
    return roles


def record_failed_login(user: User) -> None:
    user.failed_login_attempts += 1
    if user.failed_login_attempts >= settings.AUTH_MAX_FAILED_ATTEMPTS:
        user.locked_until = timezone.now() + timedelta(minutes=settings.AUTH_LOCKOUT_MINUTES)
    user.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])
    record_event(
        action="identity.login_failed",
        object_type="identity.User",
        object_id=user.id,
        actor=user,
        outcome=AuditEvent.Outcome.FAILURE,
        after_state={"failed_login_attempts": user.failed_login_attempts, "locked": user.is_locked},
    )


def record_successful_login(user: User) -> None:
    user.failed_login_attempts = 0
    user.locked_until = None
    user.save(update_fields=["failed_login_attempts", "locked_until"])
    record_event(
        action="identity.login",
        object_type="identity.User",
        object_id=user.id,
        actor=user,
        outcome=AuditEvent.Outcome.SUCCESS,
    )


def assign_role(
    *,
    user: User,
    role: Role,
    actor: User,
    scope_type: str = UserRole.ScopeType.ORGANIZATION,
    scope_id=None,
) -> UserRole:
    assignment, created = UserRole.objects.get_or_create(
        user=user,
        role=role,
        scope_type=scope_type,
        scope_id=scope_id,
    )
    if created:
        record_event(
            action="identity.role_assigned",
            object_type="identity.UserRole",
            object_id=assignment.id,
            actor=actor,
            after_state={"user": user.email, "role": role.code, "scope_type": scope_type},
        )
    return assignment


def deactivate_user(*, user: User, actor: User, reason: str = "") -> User:
    before = {"is_active": user.is_active}
    user.is_active = False
    user.save(update_fields=["is_active"])
    record_event(
        action="identity.user_deactivated",
        object_type="identity.User",
        object_id=user.id,
        actor=actor,
        reason=reason,
        before_state=before,
        after_state={"is_active": False},
    )
    return user
