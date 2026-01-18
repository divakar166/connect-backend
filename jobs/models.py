import uuid
from django.db import models
from authentication.models import Recruiter
from authentication.utils import generate_job_id


class Job(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job_id = models.CharField(max_length=50, unique=True, editable=False)
    job_title = models.CharField(max_length=255)
    job_type = models.CharField(max_length=100)
    job_location = models.CharField(max_length=100)
    company_name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    experience = models.CharField(max_length=100)
    skills = models.JSONField(default=list)  # Array of skills
    salary = models.CharField(max_length=100)
    start_date = models.DateField()
    apply_by = models.DateField()
    openings = models.IntegerField()
    about = models.TextField()
    recruiter = models.ForeignKey(Recruiter, on_delete=models.CASCADE, related_name='jobs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'jobs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recruiter']),
            models.Index(fields=['apply_by']),
            models.Index(fields=['job_id']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.job_id:
            self.job_id = generate_job_id()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.job_title} at {self.company_name}"
