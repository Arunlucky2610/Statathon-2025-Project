from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
import json
import random
from .models import CustomUser, CitizenProfile, OTPVerification
import logging

logger = logging.getLogger(__name__)

def landing_page(request):
    """Landing page with animated Indian map and title"""
    return render(request, 'authentication/landing.html')

@api_view(['POST'])
@permission_classes([AllowAny])
def citizen_register(request):
    """Register a new citizen user"""
    try:
        data = request.data
        
        # Check if mobile number already exists
        if CustomUser.objects.filter(mobile_number=data.get('mobile_number')).exists():
            return Response({'error': 'Mobile number already registered'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Create user
        user = CustomUser.objects.create_user(
            username=data.get('mobile_number'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            mobile_number=data.get('mobile_number'),
            user_type='citizen'
        )
        
        # Create citizen profile
        CitizenProfile.objects.create(
            user=user,
            state=data.get('state'),
            area_type=data.get('area_type'),
            age_group=data.get('age_group'),
            gender=data.get('gender'),
            education_level=data.get('education_level', ''),
            occupation=data.get('occupation', '')
        )
        
        return Response({'message': 'Citizen registered successfully', 'user_id': user.id}, 
                       status=status.HTTP_201_CREATED)
    
    except Exception as e:
        logger.error(f"Citizen registration error: {str(e)}")
        return Response({'error': 'Registration failed'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def government_register(request):
    """Register a new government officer"""
    try:
        data = request.data
        
        # Check if government ID already exists
        if CustomUser.objects.filter(government_id=data.get('government_id')).exists():
            return Response({'error': 'Government ID already registered'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Create government user
        user = CustomUser.objects.create_user(
            username=data.get('government_id'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            email=data.get('email'),
            government_id=data.get('government_id'),
            user_type='government',
            password=data.get('password')
        )
        
        return Response({'message': 'Government officer registered successfully', 'user_id': user.id}, 
                       status=status.HTTP_201_CREATED)
    
    except Exception as e:
        logger.error(f"Government registration error: {str(e)}")
        return Response({'error': 'Registration failed'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def send_otp(request):
    """Send OTP to mobile number for citizen login"""
    try:
        mobile_number = request.data.get('mobile_number')
        
        if not mobile_number:
            return Response({'error': 'Mobile number is required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Generate 6-digit OTP
        otp_code = str(random.randint(100000, 999999))
        
        # Store OTP in database
        expires_at = timezone.now() + timedelta(minutes=5)
        OTPVerification.objects.create(
            mobile_number=mobile_number,
            otp_code=otp_code,
            expires_at=expires_at
        )
        
        # TODO: Integrate with Twilio to send actual SMS
        # For now, we'll just log the OTP (remove in production)
        logger.info(f"OTP for {mobile_number}: {otp_code}")
        
        return Response({'message': 'OTP sent successfully'}, 
                       status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Send OTP error: {str(e)}")
        return Response({'error': 'Failed to send OTP'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    """Verify OTP and login citizen"""
    try:
        mobile_number = request.data.get('mobile_number')
        otp_code = request.data.get('otp_code')
        
        # Find the latest OTP for this mobile number
        otp_verification = OTPVerification.objects.filter(
            mobile_number=mobile_number,
            otp_code=otp_code,
            is_verified=False,
            expires_at__gt=timezone.now()
        ).first()
        
        if not otp_verification:
            return Response({'error': 'Invalid or expired OTP'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Mark OTP as verified
        otp_verification.is_verified = True
        otp_verification.save()
        
        # Get or create user
        user = CustomUser.objects.filter(mobile_number=mobile_number).first()
        if not user:
            # Auto-create user for new mobile numbers
            user = CustomUser.objects.create(
                mobile_number=mobile_number,
                username=mobile_number,  # Use mobile as username
                user_type='citizen',
                is_mobile_verified=True,
                first_name='Citizen',  # Default name, can be updated later
                last_name=f'User{mobile_number[-4:]}'  # Last 4 digits for uniqueness
            )
        else:
            user.is_mobile_verified = True
            user.save()
        
        login(request, user)
        
        return Response({
            'message': 'Login successful',
            'user_type': user.user_type,
            'user_id': user.id,
            'redirect_url': '/surveys/take/' if user.user_type == 'citizen' else '/dashboard/'
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Verify OTP error: {str(e)}")
        return Response({'error': 'OTP verification failed'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def citizen_login(request):
    """Login citizen with mobile and OTP"""
    mobile_number = request.data.get('mobile_number')
    
    if not mobile_number:
        return Response({'error': 'Mobile number is required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    # Check if user exists
    user = CustomUser.objects.filter(mobile_number=mobile_number, user_type='citizen').first()
    if not user:
        return Response({'error': 'User not found. Please register first.'}, 
                       status=status.HTTP_404_NOT_FOUND)
    
    return Response({'message': 'Please verify OTP to continue'}, 
                   status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def government_login(request):
    """Login government officer with ID and password"""
    try:
        government_id = request.data.get('government_id')
        password = request.data.get('password')
        
        # Authenticate government officer
        user = authenticate(request, username=government_id, password=password)
        
        if user and user.user_type == 'government':
            login(request, user)
            return Response({
                'message': 'Login successful',
                'user_type': user.user_type,
                'user_id': user.id
            }, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid credentials'}, 
                          status=status.HTTP_401_UNAUTHORIZED)
    
    except Exception as e:
        logger.error(f"Government login error: {str(e)}")
        return Response({'error': 'Login failed'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Logout user"""
    logout(request)
    return Response({'message': 'Logged out successfully'}, 
                   status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """Get user profile information"""
    user = request.user
    data = {
        'id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'user_type': user.user_type,
        'mobile_number': user.mobile_number,
        'is_mobile_verified': user.is_mobile_verified,
    }
    
    if user.user_type == 'citizen' and hasattr(user, 'citizen_profile'):
        profile = user.citizen_profile
        data.update({
            'state': profile.state,
            'area_type': profile.area_type,
            'age_group': profile.age_group,
            'gender': profile.gender,
            'education_level': profile.education_level,
            'occupation': profile.occupation,
        })
    
    return Response(data, status=status.HTTP_200_OK)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """Update user profile"""
    try:
        user = request.user
        data = request.data
        
        # Update user fields
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        user.save()
        
        # Update citizen profile if applicable
        if user.user_type == 'citizen' and hasattr(user, 'citizen_profile'):
            profile = user.citizen_profile
            profile.state = data.get('state', profile.state)
            profile.area_type = data.get('area_type', profile.area_type)
            profile.age_group = data.get('age_group', profile.age_group)
            profile.gender = data.get('gender', profile.gender)
            profile.education_level = data.get('education_level', profile.education_level)
            profile.occupation = data.get('occupation', profile.occupation)
            profile.save()
        
        return Response({'message': 'Profile updated successfully'}, 
                       status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Profile update error: {str(e)}")
        return Response({'error': 'Profile update failed'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)
