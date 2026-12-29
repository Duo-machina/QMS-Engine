from django.contrib import admin

from documents.models import Document, DocumentApproval, DocumentVersion

admin.site.register(Document)
admin.site.register(DocumentVersion)
admin.site.register(DocumentApproval)
