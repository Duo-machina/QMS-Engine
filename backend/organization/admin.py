from django.contrib import admin

from organization.models import Department, Location, Membership, Organization, Responsibility, Team

admin.site.register(Organization)
admin.site.register(Department)
admin.site.register(Location)
admin.site.register(Team)
admin.site.register(Membership)
admin.site.register(Responsibility)
