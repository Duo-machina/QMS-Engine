from django.contrib import admin
from .models import CAPA


@admin.register(CAPA)
class CAPAAdmin(admin.ModelAdmin):
    list_display = ['finding', 'owner', 'status', 'due_date', 'created_at']
    list_filter = ['status', 'due_date']
    search_fields = ['root_cause', 'action']
    raw_id_fields = ['finding', 'owner']
