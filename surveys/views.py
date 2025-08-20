from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import Survey, SurveyResponse, SurveySession
from authentication.models import CustomUser
import logging

logger = logging.getLogger(__name__)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def survey_list(request):
    """Get list of active surveys"""
    try:
        surveys = Survey.objects.filter(is_active=True).order_by('order', 'created_at')
        data = []
        
        for survey in surveys:
            survey_data = {
                'id': survey.id,
                'title': survey.title,
                'description': survey.description,
                'question_type': survey.question_type,
                'choices': survey.choices,
                'order': survey.order,
            }
            
            # Check if user has already responded to this survey
            if request.user.user_type == 'citizen':
                has_responded = SurveyResponse.objects.filter(
                    user=request.user, 
                    survey=survey
                ).exists()
                survey_data['has_responded'] = has_responded
            
            data.append(survey_data)
        
        return Response({'surveys': data}, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Survey list error: {str(e)}")
        return Response({'error': 'Failed to fetch surveys'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def survey_detail(request, survey_id):
    """Get survey details"""
    try:
        survey = get_object_or_404(Survey, id=survey_id, is_active=True)
        
        data = {
            'id': survey.id,
            'title': survey.title,
            'description': survey.description,
            'question_type': survey.question_type,
            'choices': survey.choices,
            'order': survey.order,
        }
        
        # Check if user has already responded
        if request.user.user_type == 'citizen':
            response = SurveyResponse.objects.filter(
                user=request.user, 
                survey=survey
            ).first()
            
            if response:
                data['user_response'] = {
                    'response_text': response.response_text,
                    'response_choice': response.response_choice,
                    'response_rating': response.response_rating,
                    'response_boolean': response.response_boolean,
                    'submitted_at': response.submitted_at,
                }
        
        return Response(data, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Survey detail error: {str(e)}")
        return Response({'error': 'Failed to fetch survey'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_response(request):
    """Submit survey response"""
    try:
        if request.user.user_type != 'citizen':
            return Response({'error': 'Only citizens can submit survey responses'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        survey_id = request.data.get('survey_id')
        survey = get_object_or_404(Survey, id=survey_id, is_active=True)
        
        # Check if user has already responded
        if SurveyResponse.objects.filter(user=request.user, survey=survey).exists():
            return Response({'error': 'You have already responded to this survey'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Create response based on question type
        response_data = {
            'user': request.user,
            'survey': survey,
        }
        
        if survey.question_type == 'text':
            response_data['response_text'] = request.data.get('response_text')
        elif survey.question_type == 'choice':
            response_data['response_choice'] = request.data.get('response_choice')
        elif survey.question_type == 'rating':
            response_data['response_rating'] = request.data.get('response_rating')
        elif survey.question_type == 'boolean':
            response_data['response_boolean'] = request.data.get('response_boolean')
        
        SurveyResponse.objects.create(**response_data)
        
        # Update survey session
        session = SurveySession.objects.filter(
            user=request.user, 
            is_completed=False
        ).first()
        
        if session:
            session.answered_questions += 1
            if session.answered_questions >= session.total_questions:
                session.is_completed = True
                session.completed_at = timezone.now()
            session.save()
        
        return Response({'message': 'Response submitted successfully'}, 
                       status=status.HTTP_201_CREATED)
    
    except Exception as e:
        logger.error(f"Submit response error: {str(e)}")
        return Response({'error': 'Failed to submit response'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_survey_session(request):
    """Start a new survey session for citizen"""
    try:
        if request.user.user_type != 'citizen':
            return Response({'error': 'Only citizens can start survey sessions'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        # Check if there's an incomplete session
        existing_session = SurveySession.objects.filter(
            user=request.user, 
            is_completed=False
        ).first()
        
        if existing_session:
            return Response({
                'message': 'Session already exists',
                'session_id': existing_session.id,
                'progress': existing_session.completion_percentage
            }, status=status.HTTP_200_OK)
        
        # Get total number of active surveys
        total_questions = Survey.objects.filter(is_active=True).count()
        
        # Create new session
        session = SurveySession.objects.create(
            user=request.user,
            total_questions=total_questions
        )
        
        return Response({
            'message': 'Survey session started',
            'session_id': session.id,
            'total_questions': total_questions
        }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        logger.error(f"Start session error: {str(e)}")
        return Response({'error': 'Failed to start session'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_survey_session(request, session_id):
    """Complete a survey session"""
    try:
        session = get_object_or_404(SurveySession, id=session_id, user=request.user)
        
        session.is_completed = True
        session.completed_at = timezone.now()
        session.save()
        
        return Response({'message': 'Survey session completed successfully'}, 
                       status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Complete session error: {str(e)}")
        return Response({'error': 'Failed to complete session'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_session(request):
    """Get current survey session info"""
    try:
        if request.user.user_type != 'citizen':
            return Response({'error': 'Only citizens have survey sessions'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        session = SurveySession.objects.filter(
            user=request.user, 
            is_completed=False
        ).first()
        
        if not session:
            return Response({'message': 'No active session found'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'session_id': session.id,
            'total_questions': session.total_questions,
            'answered_questions': session.answered_questions,
            'completion_percentage': session.completion_percentage,
            'started_at': session.started_at,
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Current session error: {str(e)}")
        return Response({'error': 'Failed to fetch session'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@login_required
def take_survey(request):
    """Render survey taking interface for citizens"""
    if request.user.user_type != 'citizen':
        return redirect('dashboard:dashboard_home')
    
    surveys = Survey.objects.filter(is_active=True).order_by('order')
    responded_survey_ids = SurveyResponse.objects.filter(
        user=request.user
    ).values_list('survey_id', flat=True)
    
    context = {
        'surveys': surveys,
        'responded_survey_ids': list(responded_survey_ids),
    }
    
    return render(request, 'surveys/take_survey.html', context)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def survey_results(request):
    """Get survey results for current user"""
    try:
        if request.user.user_type != 'citizen':
            return Response({'error': 'Only citizens can view their results'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        responses = SurveyResponse.objects.filter(user=request.user).select_related('survey')
        
        data = []
        for response in responses:
            result = {
                'survey_id': response.survey.id,
                'survey_title': response.survey.title,
                'question_type': response.survey.question_type,
                'submitted_at': response.submitted_at,
            }
            
            # Add response based on type
            if response.survey.question_type == 'text':
                result['response'] = response.response_text
            elif response.survey.question_type == 'choice':
                result['response'] = response.response_choice
            elif response.survey.question_type == 'rating':
                result['response'] = response.response_rating
            elif response.survey.question_type == 'boolean':
                result['response'] = response.response_boolean
            
            data.append(result)
        
        return Response({'results': data}, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Survey results error: {str(e)}")
        return Response({'error': 'Failed to fetch results'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)
