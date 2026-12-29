from django.contrib import admin

from processes.models import Process, ProcessInteraction, ProcessVersion

admin.site.register(Process)
admin.site.register(ProcessVersion)
admin.site.register(ProcessInteraction)
