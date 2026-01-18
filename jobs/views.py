from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.utils import timezone
from authentication.models import Recruiter
from .models import Job
from .serializers import JobSerializer, JobCreateSerializer, JobUpdateSerializer


def get_recruiter_from_token(request):
    """Extract recruiter from JWT token"""
    jwt_auth = JWTAuthentication()
    try:
        validated_token = jwt_auth.get_validated_token(request.headers.get('Authorization').split(' ')[1])
        user_id = validated_token.get('user_id')
        recruiter = Recruiter.objects.get(id=user_id)
        return recruiter
    except Exception as e:
        return None


@api_view(['POST'])
def add_job(request):
    """Create a new job (requires authentication)"""
    # Get recruiter from token
    recruiter = get_recruiter_from_token(request)
    if not recruiter:
        return Response(
            {'error': 'Unauthorized'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    serializer = JobCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Convert skills string to array
        skills_str = serializer.validated_data.pop('skills')
        skills_array = [skill.strip() for skill in skills_str.split(',')]
        
        # Create job
        job = Job.objects.create(
            recruiter=recruiter,
            skills=skills_array,
            **serializer.validated_data
        )
        
        return Response(
            {'message': 'Job created successfully!'},
            status=status.HTTP_201_CREATED
        )
    except Exception as e:
        return Response(
            {'error': 'Failed to create job.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_all_jobs(request):
    """Get all jobs (public)"""
    jobs = Job.objects.all()
    serializer = JobSerializer(jobs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_jobs_by_recruiter(request):
    """Get jobs by authenticated recruiter"""
    recruiter = get_recruiter_from_token(request)
    if not recruiter:
        return Response(
            {'error': 'Unauthorized'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    jobs = Job.objects.filter(recruiter=recruiter)
    serializer = JobSerializer(jobs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_job_by_id(request, job_id):
    """Get job by job_id (public)"""
    try:
        job = Job.objects.get(job_id=job_id)
        serializer = JobSerializer(job)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Job.DoesNotExist:
        return Response(
            {'error': 'Job not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_latest_jobs(request):
    """Get latest 10 jobs (public)"""
    jobs = Job.objects.all()[:10]
    serializer = JobSerializer(jobs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_job_count_by_recruiter(request):
    """Get job counts for authenticated recruiter"""
    recruiter = get_recruiter_from_token(request)
    if not recruiter:
        return Response(
            {'error': 'Unauthorized'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    jobs = Job.objects.filter(recruiter=recruiter)
    total = jobs.count()
    active = jobs.filter(apply_by__gte=timezone.now().date()).count()
    expired = jobs.filter(apply_by__lt=timezone.now().date()).count()
    
    return Response({
        'total': total,
        'active': active,
        'expired': expired
    }, status=status.HTTP_200_OK)


@api_view(['PATCH'])
def update_job(request, id):
    """Update a job (requires authentication and ownership)"""
    recruiter = get_recruiter_from_token(request)
    if not recruiter:
        return Response(
            {'error': 'Unauthorized'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    try:
        job = Job.objects.get(id=id)
    except Job.DoesNotExist:
        return Response(
            {'error': 'Job not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check ownership
    if job.recruiter.id != recruiter.id:
        return Response(
            {'error': 'You do not have permission to update this job'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = JobUpdateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Update job fields
    for field, value in serializer.validated_data.items():
        if field == 'skills' and isinstance(value, str):
            value = [skill.strip() for skill in value.split(',')]
        setattr(job, field, value)
    
    job.save()
    
    updated_serializer = JobSerializer(job)
    return Response(updated_serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def delete_job(request, id):
    """Delete a job (requires authentication and ownership)"""
    recruiter = get_recruiter_from_token(request)
    if not recruiter:
        return Response(
            {'error': 'Unauthorized'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    try:
        job = Job.objects.get(id=id)
    except Job.DoesNotExist:
        return Response(
            {'error': 'Job not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check ownership
    if job.recruiter.id != recruiter.id:
        return Response(
            {'error': 'You do not have permission to delete this job'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    job.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
