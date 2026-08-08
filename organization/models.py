from django.db import models
from django.contrib.auth.models import AbstractUser


class Organization(models.Model):
    """Single workspace per installation. One Organization is created during setup."""
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class OrganizationProfile(models.Model):
    organization = models.OneToOneField(Organization, on_delete=models.CASCADE, related_name='profile', null=True, blank=True)
    certification_goals = models.JSONField(default=list)  # e.g., ["ISO27001", "SOC2"]
    scope = models.TextField()
    exclusions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Organization Profile"
        verbose_name_plural = "Organization Profiles"

    def __str__(self):
        return f"{self.organization.name if self.organization else 'Organization'} Profile"


class Role(models.Model):
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('admin', 'Admin'),
        ('compliance_manager', 'Compliance Manager'),
        ('internal_auditor', 'Internal Auditor'),
        ('auditor', 'Auditor'),
        ('member', 'Member'),
        ('external_auditor', 'External Auditor'),
    ]

    name = models.CharField(max_length=50, choices=ROLE_CHOICES, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.get_name_display()


class Membership(models.Model):
    """Links a User to the Organization with a specific Role."""
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey('User', on_delete=models.CASCADE, related_name='memberships')
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, related_name='memberships')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['organization', 'user']

    def __str__(self):
        return f"{self.user} @ {self.organization} ({self.role.get_name_display() if self.role else 'Member'})"


class User(AbstractUser):
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    department = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.email or self.username} ({self.role.get_name_display() if self.role else 'Member'})"