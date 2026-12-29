from __future__ import annotations

import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone

from core.models.base import TimestampedModel


class UserManager(BaseUserManager["User"]):
    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields):
        if not email:
            raise ValueError("The email address must be set.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom email-based user model using UUID primary key."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None  # type: ignore[assignment]
    email = models.EmailField(unique=True, db_index=True)
    failed_login_attempts = models.PositiveSmallIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()  # type: ignore[assignment]

    class Meta:
        ordering = ["email"]

    @property
    def is_locked(self) -> bool:
        return bool(self.locked_until and self.locked_until > timezone.now())

    @property
    def full_name(self) -> str:
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.email

    def __str__(self) -> str:
        return self.email


class UserProfile(TimestampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        ON_LEAVE = "on_leave", "On Leave"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    employee_code = models.CharField(max_length=50, blank=True)
    job_title = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    def __str__(self) -> str:
        return f"{self.user.email} ({self.job_title or 'Staff'})"


class SystemRoleCode(models.TextChoices):
    SYSTEM_ADMIN = "system_admin", "System Administrator"
    IMS_MANAGER = "ims_manager", "IMS Manager"
    QUALITY_MANAGER = "quality_manager", "Quality Manager"
    INFOSEC_MANAGER = "infosec_manager", "Information Security Manager"
    ENV_MANAGER = "env_manager", "Environmental Manager"
    INTERNAL_AUDITOR = "internal_auditor", "Internal Auditor"
    LEAD_AUDITOR = "lead_auditor", "Lead Auditor"
    PROCESS_OWNER = "process_owner", "Process Owner"
    DOCUMENT_CONTROLLER = "document_controller", "Document Controller"
    CAPA_OWNER = "capa_owner", "CAPA Owner"
    MANAGEMENT_REVIEWER = "management_reviewer", "Management Reviewer"
    OBSERVER = "observer", "Read-only Observer"


class Role(TimestampedModel):
    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    system_role = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class UserRole(TimestampedModel):
    class ScopeType(models.TextChoices):
        ORGANIZATION = "organization", "Organization"
        DEPARTMENT = "department", "Department"
        LOCATION = "location", "Location"
        PROCESS = "process", "Process"
        FRAMEWORK = "framework", "Framework"

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="assignments")
    scope_type = models.CharField(
        max_length=30,
        choices=ScopeType.choices,
        default=ScopeType.ORGANIZATION,
    )
    scope_id = models.UUIDField(null=True, blank=True)
    effective_from = models.DateField(default=timezone.localdate)
    effective_to = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role", "scope_type", "scope_id"],
                name="unique_user_role_scope",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user.email} -> {self.role.code} ({self.scope_type})"
