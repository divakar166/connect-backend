from rest_framework import serializers
from .models import Developer, Recruiter


class DeveloperRegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    
    def validate_email(self, value):
        if Developer.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email is already in use.")
        return value


class DeveloperLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class RecruiterRegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    mobile = serializers.RegexField(
        regex=r'^\d{10}$',
        error_messages={'invalid': 'Invalid mobile number. Must be 10 digits.'}
    )
    
    def validate_email(self, value):
        if Recruiter.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email is already in use.")
        return value


class RecruiterLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class TokenVerificationSerializer(serializers.Serializer):
    token = serializers.CharField()
