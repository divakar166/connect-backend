from rest_framework import serializers
from .models import Job


class JobSerializer(serializers.ModelSerializer):
    """Full job serialization"""
    recruiter = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = [
            'id', 'job_id', 'job_title', 'job_type', 'job_location',
            'company_name', 'location', 'experience', 'skills', 'salary',
            'start_date', 'apply_by', 'openings', 'about', 'recruiter',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'job_id', 'created_at', 'updated_at']
    
    def get_recruiter(self, obj):
        return str(obj.recruiter.id)


class JobCreateSerializer(serializers.Serializer):
    """Validation for job creation"""
    job_title = serializers.CharField(max_length=255)
    job_type = serializers.CharField(max_length=100)
    job_location = serializers.CharField(max_length=100)
    company_name = serializers.CharField(max_length=255)
    location = serializers.CharField(max_length=255)
    experience = serializers.CharField(max_length=100)
    skills = serializers.CharField()  # Will be converted to array
    salary = serializers.CharField(max_length=100)
    start_date = serializers.DateField()
    apply_by = serializers.DateField()
    openings = serializers.IntegerField(min_value=1)
    about = serializers.CharField()
    
    def validate(self, data):
        if data['apply_by'] <= data['start_date']:
            raise serializers.ValidationError({
                'apply_by': 'Apply By date must be after Start Date'
            })
        return data


class JobUpdateSerializer(serializers.Serializer):
    """Validation for job updates"""
    job_title = serializers.CharField(max_length=255, required=False)
    job_type = serializers.CharField(max_length=100, required=False)
    job_location = serializers.CharField(max_length=100, required=False)
    company_name = serializers.CharField(max_length=255, required=False)
    location = serializers.CharField(max_length=255, required=False)
    experience = serializers.CharField(max_length=100, required=False)
    skills = serializers.CharField(required=False)
    salary = serializers.CharField(max_length=100, required=False)
    start_date = serializers.DateField(required=False)
    apply_by = serializers.DateField(required=False)
    openings = serializers.IntegerField(min_value=1, required=False)
    about = serializers.CharField(required=False)
