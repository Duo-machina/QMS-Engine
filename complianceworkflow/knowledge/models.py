from django.db import models
from organization.models import User
from framework.models import Framework, Control
from evidence.models import Evidence


class KnowledgeCollection(models.Model):
    SOURCE_CHOICES = [
        ('framework', 'Framework'),
        ('policy', 'Policy'),
        ('evidence', 'Evidence'),
        ('audit', 'Audit'),
        ('capa', 'CAPA'),
        ('custom', 'Custom'),
    ]

    name = models.CharField(max_length=255)
    source_type = models.CharField(max_length=50, choices=SOURCE_CHOICES)
    framework = models.ForeignKey(Framework, on_delete=models.SET_NULL, null=True, blank=True, related_name='knowledge_collections')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class KnowledgeDocument(models.Model):
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('processing', 'Processing'),
        ('indexed', 'Indexed'),
        ('failed', 'Failed'),
    ]

    collection = models.ForeignKey(KnowledgeCollection, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=255)
    evidence = models.ForeignKey(Evidence, on_delete=models.SET_NULL, null=True, blank=True, related_name='knowledge_documents')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='knowledge_documents')
    content_hash = models.CharField(max_length=128, blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='queued')
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class KnowledgeChunk(models.Model):
    document = models.ForeignKey(KnowledgeDocument, on_delete=models.CASCADE, related_name='chunks')
    control = models.ForeignKey(Control, on_delete=models.SET_NULL, null=True, blank=True, related_name='knowledge_chunks')
    chunk_index = models.PositiveIntegerField()
    content = models.TextField()
    token_count = models.PositiveIntegerField(default=0)
    embedding_model = models.CharField(max_length=100, blank=True)
    embedding_vector_id = models.CharField(max_length=255, blank=True)
    embedding = models.JSONField(default=list, blank=True)
    embedding_dimension = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['document', 'chunk_index']
        unique_together = ['document', 'chunk_index']

    def __str__(self):
        return f"{self.document.title} chunk {self.chunk_index}"
