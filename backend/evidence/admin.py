from django.contrib import admin

from evidence.models import (
    ControlEvidenceLink,
    EvidenceAccessLog,
    EvidenceRecord,
    EvidenceReview,
    EvidenceVersion,
    RequirementEvidenceLink,
    RiskEvidenceLink,
)

admin.site.register(EvidenceRecord)
admin.site.register(EvidenceVersion)
admin.site.register(EvidenceReview)
admin.site.register(EvidenceAccessLog)
admin.site.register(RequirementEvidenceLink)
admin.site.register(ControlEvidenceLink)
admin.site.register(RiskEvidenceLink)
