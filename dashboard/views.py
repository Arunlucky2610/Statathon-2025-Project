from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import datetime, timedelta
import csv
import json
from authentication.models import CustomUser, CitizenProfile
from surveys.models import Survey, SurveyResponse, SurveySession
from .models import AnalyticsSnapshot, DashboardLog, Alert
import logging

logger = logging.getLogger(__name__)

@login_required
def dashboard_home(request):
    """Main dashboard view for government officers"""
    if request.user.user_type != 'government':
        return redirect('authentication:landing')
    
    # Log dashboard access
    DashboardLog.objects.create(
        officer=request.user,
        actions_performed=['dashboard_access']
    )
    
    context = {
        'user': request.user,
        'total_citizens': CustomUser.objects.filter(user_type='citizen').count(),
        'total_responses': SurveyResponse.objects.count(),
        'active_surveys': Survey.objects.filter(is_active=True).count(),
        'pending_alerts': Alert.objects.filter(is_resolved=False).count(),
    }
    
    return render(request, 'dashboard/dashboard_home.html', context)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_data(request):
    """Get comprehensive analytics data"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get basic statistics
        total_citizens = CustomUser.objects.filter(user_type='citizen').count()
        total_responses = SurveyResponse.objects.count()
        completed_sessions = SurveySession.objects.filter(is_completed=True).count()
        
        # Calculate completion rate
        total_sessions = SurveySession.objects.count()
        completion_rate = (completed_sessions / total_sessions * 100) if total_sessions > 0 else 0
        
        # Get state-wise data
        state_data = CitizenProfile.objects.values('state').annotate(
            count=Count('state')
        ).order_by('-count')
        
        # Get urban vs rural data
        area_data = CitizenProfile.objects.values('area_type').annotate(
            count=Count('area_type')
        )
        
        # Get age group data
        age_data = CitizenProfile.objects.values('age_group').annotate(
            count=Count('age_group')
        ).order_by('age_group')
        
        # Get gender data
        gender_data = CitizenProfile.objects.values('gender').annotate(
            count=Count('gender')
        )
        
        # Recent activity (last 7 days)
        last_week = timezone.now() - timedelta(days=7)
        recent_registrations = CustomUser.objects.filter(
            user_type='citizen',
            date_joined__gte=last_week
        ).count()
        
        recent_responses = SurveyResponse.objects.filter(
            submitted_at__gte=last_week
        ).count()
        
        data = {
            'overview': {
                'total_citizens': total_citizens,
                'total_responses': total_responses,
                'completion_rate': round(completion_rate, 2),
                'active_surveys': Survey.objects.filter(is_active=True).count(),
                'recent_registrations': recent_registrations,
                'recent_responses': recent_responses,
            },
            'state_wise': list(state_data),
            'area_type': list(area_data),
            'age_groups': list(age_data),
            'gender_distribution': list(gender_data),
        }
        
        return Response(data, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Analytics data error: {str(e)}")
        return Response({'error': 'Failed to fetch analytics'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def state_wise_analytics(request):
    """Get detailed state-wise analytics"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        state_param = request.GET.get('state')
        
        query = CitizenProfile.objects.all()
        if state_param:
            query = query.filter(state=state_param)
        
        # Get state-wise data with demographics
        state_analytics = {}
        
        for profile in query.select_related('user'):
            state = profile.state
            if state not in state_analytics:
                state_analytics[state] = {
                    'total_citizens': 0,
                    'urban': 0,
                    'rural': 0,
                    'age_groups': {},
                    'gender': {'male': 0, 'female': 0, 'other': 0},
                    'responses_count': 0,
                }
            
            state_analytics[state]['total_citizens'] += 1
            state_analytics[state][profile.area_type] += 1
            
            if profile.age_group not in state_analytics[state]['age_groups']:
                state_analytics[state]['age_groups'][profile.age_group] = 0
            state_analytics[state]['age_groups'][profile.age_group] += 1
            
            state_analytics[state]['gender'][profile.gender] += 1
            
            # Count responses for this user
            responses_count = SurveyResponse.objects.filter(user=profile.user).count()
            state_analytics[state]['responses_count'] += responses_count
        
        return Response(state_analytics, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"State analytics error: {str(e)}")
        return Response({'error': 'Failed to fetch state analytics'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def demographic_analytics(request):
    """Get demographic breakdown analytics"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Education level distribution
        education_data = CitizenProfile.objects.exclude(
            education_level=''
        ).values('education_level').annotate(
            count=Count('education_level')
        ).order_by('-count')
        
        # Occupation distribution
        occupation_data = CitizenProfile.objects.exclude(
            occupation=''
        ).values('occupation').annotate(
            count=Count('occupation')
        ).order_by('-count')[:10]  # Top 10 occupations
        
        # Cross-demographic analysis
        urban_rural_by_age = CitizenProfile.objects.values(
            'area_type', 'age_group'
        ).annotate(count=Count('id')).order_by('age_group', 'area_type')
        
        gender_by_state = CitizenProfile.objects.values(
            'state', 'gender'
        ).annotate(count=Count('id')).order_by('state', 'gender')
        
        data = {
            'education_levels': list(education_data),
            'top_occupations': list(occupation_data),
            'urban_rural_by_age': list(urban_rural_by_age),
            'gender_by_state': list(gender_by_state),
        }
        
        return Response(data, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Demographic analytics error: {str(e)}")
        return Response({'error': 'Failed to fetch demographic analytics'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def trend_analytics(request):
    """Get trend analytics over time"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        days = int(request.GET.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        # Daily registration trends
        daily_registrations = CustomUser.objects.filter(
            user_type='citizen',
            date_joined__gte=start_date
        ).extra(
            select={'day': 'date(date_joined)'}
        ).values('day').annotate(count=Count('id')).order_by('day')
        
        # Daily response trends
        daily_responses = SurveyResponse.objects.filter(
            submitted_at__gte=start_date
        ).extra(
            select={'day': 'date(submitted_at)'}
        ).values('day').annotate(count=Count('id')).order_by('day')
        
        # Survey completion trends
        daily_completions = SurveySession.objects.filter(
            completed_at__gte=start_date,
            is_completed=True
        ).extra(
            select={'day': 'date(completed_at)'}
        ).values('day').annotate(count=Count('id')).order_by('day')
        
        data = {
            'daily_registrations': list(daily_registrations),
            'daily_responses': list(daily_responses),
            'daily_completions': list(daily_completions),
        }
        
        return Response(data, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Trend analytics error: {str(e)}")
        return Response({'error': 'Failed to fetch trend analytics'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_csv(request):
    """Export survey data as CSV"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="survey_data.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'User ID', 'Name', 'Mobile', 'State', 'Area Type', 'Age Group', 
            'Gender', 'Survey Title', 'Response', 'Submitted At'
        ])
        
        # Get all survey responses with user data
        responses = SurveyResponse.objects.select_related(
            'user__citizen_profile', 'survey'
        ).all()
        
        for resp in responses:
            profile = resp.user.citizen_profile
            response_value = (
                resp.response_text or resp.response_choice or 
                resp.response_rating or resp.response_boolean
            )
            
            writer.writerow([
                resp.user.id,
                f"{resp.user.first_name} {resp.user.last_name}",
                resp.user.mobile_number,
                profile.state,
                profile.area_type,
                profile.age_group,
                profile.gender,
                resp.survey.title,
                response_value,
                resp.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
            ])
        
        return response
    
    except Exception as e:
        logger.error(f"CSV export error: {str(e)}")
        return Response({'error': 'Failed to export CSV'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_pdf(request):
    """Export analytics report as PDF"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # For now, return a message that PDF export needs to be implemented
        # In production, you would use libraries like reportlab or weasyprint
        return Response({
            'message': 'PDF export functionality will be implemented with reportlab library'
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"PDF export error: {str(e)}")
        return Response({'error': 'Failed to export PDF'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def realtime_stats(request):
    """Get real-time statistics for dashboard"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get stats from last hour
        last_hour = timezone.now() - timedelta(hours=1)
        
        stats = {
            'new_registrations_last_hour': CustomUser.objects.filter(
                user_type='citizen',
                date_joined__gte=last_hour
            ).count(),
            'new_responses_last_hour': SurveyResponse.objects.filter(
                submitted_at__gte=last_hour
            ).count(),
            'active_sessions': SurveySession.objects.filter(
                is_completed=False,
                started_at__gte=timezone.now() - timedelta(hours=24)
            ).count(),
            'total_online_users': CustomUser.objects.filter(
                last_login__gte=timezone.now() - timedelta(minutes=30)
            ).count(),
        }
        
        return Response(stats, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Real-time stats error: {str(e)}")
        return Response({'error': 'Failed to fetch real-time stats'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def alerts_list(request):
    """Get list of system alerts"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        alerts = Alert.objects.all().order_by('-created_at')[:50]  # Latest 50 alerts
        
        data = []
        for alert in alerts:
            data.append({
                'id': alert.id,
                'alert_type': alert.alert_type,
                'priority': alert.priority,
                'title': alert.title,
                'description': alert.description,
                'is_resolved': alert.is_resolved,
                'created_at': alert.created_at,
                'resolved_at': alert.resolved_at,
                'resolved_by': alert.resolved_by.username if alert.resolved_by else None,
            })
        
        return Response({'alerts': data}, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Alerts list error: {str(e)}")
        return Response({'error': 'Failed to fetch alerts'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resolve_alert(request, alert_id):
    """Resolve a system alert"""
    try:
        if request.user.user_type != 'government':
            return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        alert = Alert.objects.get(id=alert_id)
        alert.is_resolved = True
        alert.resolved_at = timezone.now()
        alert.resolved_by = request.user
        alert.save()
        
        return Response({'message': 'Alert resolved successfully'}, 
                       status=status.HTTP_200_OK)
    
    except Alert.DoesNotExist:
        return Response({'error': 'Alert not found'}, 
                       status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Resolve alert error: {str(e)}")
        return Response({'error': 'Failed to resolve alert'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)
