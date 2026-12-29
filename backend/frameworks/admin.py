from django.contrib import admin

from frameworks.models import (
    AuditQuestionTemplate,
    Clause,
    Framework,
    FrameworkEdition,
    FrameworkImportLog,
    FrameworkInstallation,
    FrameworkRelationship,
    GuidanceReference,
    Requirement,
)

admin.site.register(Framework)
admin.site.register(FrameworkEdition)
admin.site.register(FrameworkInstallation)
admin.site.register(Clause)
admin.site.register(Requirement)
admin.site.register(GuidanceReference)
admin.site.register(AuditQuestionTemplate)
admin.site.register(FrameworkRelationship)
admin.site.register(FrameworkImportLog)
