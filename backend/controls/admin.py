from django.contrib import admin

from controls.models import Control, ControlAssessment, ProcessControlMap, RequirementControlMap

admin.site.register(Control)
admin.site.register(RequirementControlMap)
admin.site.register(ProcessControlMap)
admin.site.register(ControlAssessment)
