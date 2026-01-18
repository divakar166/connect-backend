import uuid
import secrets
from django.core.mail import send_mail
from django.conf import settings


def generate_verification_token():
    """Generate a unique verification token"""
    return secrets.token_urlsafe(32)


def send_verification_email(user_email, user_name, token, user_type):
    """
    Send verification email to user
    
    Args:
        user_email: Email address of the user
        user_name: Name of the user
        token: Verification token
        user_type: 'developer' or 'recruiter'
    """
    verification_url = f"{settings.FRONTEND_URL}/auth/verify-token?token={token}&type={user_type}"
    
    subject = 'Verify your Connect Job Portal account'
    message = f"""
    Hi {user_name},
    
    Thank you for registering with Connect Job Portal!
    
    Please verify your email address by clicking the link below:
    {verification_url}
    
    This link will expire in 24 hours.
    
    If you didn't create an account, please ignore this email.
    
    Best regards,
    Connect Job Portal Team
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user_email],
        fail_silently=False,
    )


def generate_job_id():
    """Generate a unique job ID"""
    return f"JOB-{uuid.uuid4().hex[:8].upper()}"
