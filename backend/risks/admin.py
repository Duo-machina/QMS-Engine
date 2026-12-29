from django.contrib import admin

from risks.models import (
    Opportunity,
    OpportunityAction,
    Risk,
    RiskAssessment,
    RiskControl,
    RiskMethodology,
    RiskTreatment,
)

admin.site.register(RiskMethodology)
admin.site.register(Risk)
admin.site.register(RiskAssessment)
admin.site.register(RiskTreatment)
admin.site.register(RiskControl)
admin.site.register(Opportunity)
admin.site.register(OpportunityAction)
