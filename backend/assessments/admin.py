from django.contrib import admin

from assessments.models import AssessmentItem, ReadinessAssessment

admin.site.register(ReadinessAssessment)
admin.site.register(AssessmentItem)
