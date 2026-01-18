from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Developer, Recruiter
from .serializers import (
    DeveloperRegisterSerializer,
    DeveloperLoginSerializer,
    RecruiterRegisterSerializer,
    RecruiterLoginSerializer,
    TokenVerificationSerializer
)
from .utils import generate_verification_token, send_verification_email


def get_tokens_for_user(user):
    """Generate JWT tokens for a user"""
    refresh = RefreshToken()
    refresh['user_id'] = str(user.id)
    refresh['email'] = user.email
    
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


@api_view(['POST'])
@permission_classes([AllowAny])
def developer_register(request):
    """Register a new developer"""
    serializer = DeveloperRegisterSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Check if email already exists
        if Developer.objects.filter(email=serializer.validated_data['email']).exists():
            return Response(
                {'error': 'Email is already in use.'},
                status=status.HTTP_409_CONFLICT
            )
        
        # Create developer
        developer = Developer(
            name=serializer.validated_data['name'],
            email=serializer.validated_data['email'],
        )
        developer.set_password(serializer.validated_data['password'])
        developer.verification_token = generate_verification_token()
        developer.save()
        
        # Send verification email
        try:
            send_verification_email(
                developer.email,
                developer.name,
                developer.verification_token,
                'developer'
            )
        except Exception as e:
            print(f"Failed to send verification email: {e}")
        
        return Response(
            {'message': 'Registration successful! Please check your email to verify your account.'},
            status=status.HTTP_201_CREATED
        )
    
    except Exception as e:
        return Response(
            {'error': 'Registration failed. Please try again.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def developer_login(request):
    """Login a developer"""
    serializer = DeveloperLoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid fields!'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        developer = Developer.objects.get(email=serializer.validated_data['email'])
    except Developer.DoesNotExist:
        return Response(
            {'error': "User doesn't exist!"},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check if email is verified
    if not developer.is_verified:
        return Response(
            {'error': 'Email not verified. Please verify your email to continue.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check password
    if not developer.check_password(serializer.validated_data['password']):
        return Response(
            {'error': 'Invalid credentials!'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    # Generate tokens
    tokens = get_tokens_for_user(developer)
    
    return Response({
        'message': 'Login successful!',
        'token': tokens['access'],
        'name': developer.name
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def recruiter_register(request):
    """Register a new recruiter"""
    serializer = RecruiterRegisterSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Check if email already exists
        if Recruiter.objects.filter(email=serializer.validated_data['email']).exists():
            return Response(
                {'error': 'Email is already in use.'},
                status=status.HTTP_409_CONFLICT
            )
        
        # Create recruiter
        recruiter = Recruiter(
            name=serializer.validated_data['name'],
            email=serializer.validated_data['email'],
            mobile=serializer.validated_data['mobile'],
        )
        recruiter.set_password(serializer.validated_data['password'])
        recruiter.verification_token = generate_verification_token()
        recruiter.save()
        
        # Send verification email
        try:
            send_verification_email(
                recruiter.email,
                recruiter.name,
                recruiter.verification_token,
                'recruiter'
            )
        except Exception as e:
            print(f"Failed to send verification email: {e}")
        
        return Response(
            {'message': 'Registration successful! Please check your email to verify your account.'},
            status=status.HTTP_201_CREATED
        )
    
    except Exception as e:
        return Response(
            {'error': 'Registration failed. Please try again.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def recruiter_login(request):
    """Login a recruiter"""
    serializer = RecruiterLoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid fields!'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        recruiter = Recruiter.objects.get(email=serializer.validated_data['email'])
    except Recruiter.DoesNotExist:
        return Response(
            {'error': "User doesn't exist!"},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check password
    if not recruiter.check_password(serializer.validated_data['password']):
        return Response(
            {'error': 'Invalid credentials!'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    # Generate tokens
    tokens = get_tokens_for_user(recruiter)
    
    return Response({
        'message': 'Login successful!',
        'token': tokens['access'],
        'name': recruiter.name
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_token(request):
    """Verify email token for both developers and recruiters"""
    serializer = TokenVerificationSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid token!'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    token = serializer.validated_data['token']
    
    # Try to find developer with this token
    try:
        developer = Developer.objects.get(verification_token=token)
        if developer.is_verified:
            return Response(
                {'error': 'Email already verified!'},
                status=status.HTTP_400_BAD_REQUEST
            )
        developer.is_verified = True
        developer.verification_token = None
        developer.save()
        return Response(
            {'success': 'Email verified successfully!'},
            status=status.HTTP_200_OK
        )
    except Developer.DoesNotExist:
        pass
    
    # Try to find recruiter with this token
    try:
        recruiter = Recruiter.objects.get(verification_token=token)
        if recruiter.is_verified:
            return Response(
                {'error': 'Email already verified!'},
                status=status.HTTP_400_BAD_REQUEST
            )
        recruiter.is_verified = True
        recruiter.verification_token = None
        recruiter.save()
        return Response(
            {'success': 'Email verified successfully!'},
            status=status.HTTP_200_OK
        )
    except Recruiter.DoesNotExist:
        pass
    
    return Response(
        {'error': 'Invalid or expired token!'},
        status=status.HTTP_400_BAD_REQUEST
    )
