from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Organization, OrganizationProfile, Role, Membership, User


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']


@admin.register(OrganizationProfile)
class OrganizationProfileAdmin(admin.ModelAdmin):
    list_display = ['organization', 'get_certification_goals', 'scope', 'created_at']
    search_fields = ['scope', 'organization__name']
    raw_id_fields = ['organization']

    @admin.display(description='Certification Goals')
    def get_certification_goals(self, obj):
        return ", ".join(obj.certification_goals) if obj.certification_goals else "-"


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ['organization', 'user', 'role', 'created_at']
    list_filter = ['role']
    search_fields = ['organization__name', 'user__email', 'user__username']
    raw_id_fields = ['organization', 'user', 'role']


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'role', 'department', 'is_active']
    list_filter = ['role', 'is_active']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    raw_id_fields = ['role']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Organization', {'fields': ('role', 'department', 'phone')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Organization', {'fields': ('role', 'department', 'phone')}),
    )