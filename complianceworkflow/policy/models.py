from django.db import models
from organization.models import User
from framework.models import Framework, Control


class PolicyTemplate(models.Model):
    DOCUMENT_TYPES = [
        ('policy', 'Policy'),
        ('procedure', 'Procedure'),
        ('work_instruction', 'Work Instruction'),
        ('form', 'Form'),
        ('manual', 'Manual'),
    ]

    name = models.CharField(max_length=255)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    framework = models.ForeignKey(Framework, on_delete=models.SET_NULL, null=True, blank=True, related_name='policy_templates')
    controls = models.ManyToManyField(Control, blank=True, related_name='policy_templates')
    prompt = models.TextField()
    outline = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class PolicyDocument(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('in_review', 'In Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
        ('retired', 'Retired'),
    ]

    template = models.ForeignKey(PolicyTemplate, on_delete=models.SET_NULL, null=True, blank=True, related_name='documents')
    title = models.CharField(max_length=255)
    document_type = models.CharField(max_length=50, choices=PolicyTemplate.DOCUMENT_TYPES)
    content = models.TextField()
    version = models.CharField(max_length=50, default='1.0')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft')
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_policy_documents')
    generated_by_ai = models.BooleanField(default=False)
    generation_prompt = models.TextField(blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_policy_documents')
    approved_at = models.DateTimeField(null=True, blank=True)
    next_review_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title', '-created_at']

    def __str__(self):
        return f"{self.title} v{self.version}"
