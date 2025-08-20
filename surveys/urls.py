from django.urls import path
from . import views

app_name = 'surveys'

urlpatterns = [
    # Survey management
    path('', views.survey_list, name='survey_list'),
    path('<int:survey_id>/', views.survey_detail, name='survey_detail'),
    path('submit/', views.submit_response, name='submit_response'),
    
    # Survey session management
    path('session/start/', views.start_survey_session, name='start_session'),
    path('session/<int:session_id>/complete/', views.complete_survey_session, name='complete_session'),
    path('session/current/', views.current_session, name='current_session'),
    
    # Citizen survey interface
    path('take/', views.take_survey, name='take_survey'),
    path('results/', views.survey_results, name='survey_results'),
]
