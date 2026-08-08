from django.db import models


class Framework(models.Model):
    code = models.CharField(max_length=50, unique=True)  # e.g., ISO27001, SOC2
    name = models.CharField(max_length=255)  # e.g., ISO 27001:2022
    version = models.CharField(max_length=50)  # e.g., 2022
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name} ({self.version})"


class Clause(models.Model):
    framework = models.ForeignKey(Framework, on_delete=models.CASCADE, related_name='clauses')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    code = models.CharField(max_length=50)  # e.g., A.5, A.5.1
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['framework', 'order', 'code']
        unique_together = ['framework', 'code']

    def __str__(self):
        return f"{self.framework.code} - {self.code}: {self.title}"


class Control(models.Model):
    framework = models.ForeignKey(Framework, on_delete=models.CASCADE, related_name='controls')
    clause = models.ForeignKey(Clause, on_delete=models.CASCADE, related_name='controls')
    code = models.CharField(max_length=50)  # e.g., A.5.1.1
    title = models.CharField(max_length=255)
    objective = models.TextField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['framework', 'clause', 'code']
        unique_together = ['framework', 'code']

    def __str__(self):
        return f"{self.framework.code} - {self.code}: {self.title}"


class EvidenceRequirement(models.Model):
    EVIDENCE_TYPES = [
        ('policy', 'Policy'),
        ('procedure', 'Procedure'),
        ('record', 'Record'),
        ('document', 'Document'),
        ('log', 'Log'),
        ('report', 'Report'),
        ('certificate', 'Certificate'),
        ('other', 'Other'),
    ]

    control = models.ForeignKey(Control, on_delete=models.CASCADE, related_name='evidence_requirements')
    evidence_type = models.CharField(max_length=50, choices=EVIDENCE_TYPES)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    mandatory = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['control', 'evidence_type']

    def __str__(self):
        return f"{self.control.code} - {self.title} ({'Mandatory' if self.mandatory else 'Optional'})"
