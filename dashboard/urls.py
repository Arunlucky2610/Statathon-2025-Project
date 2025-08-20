from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Dashboard main view
    path('', views.dashboard_home, name='dashboard_home'),
    
    # Analytics endpoints
    path('analytics/', views.analytics_data, name='analytics_data'),
    path('analytics/state-wise/', views.state_wise_analytics, name='state_wise_analytics'),
    path('analytics/demographics/', views.demographic_analytics, name='demographic_analytics'),
    path('analytics/trends/', views.trend_analytics, name='trend_analytics'),
    
    # Export functionality
    path('export/csv/', views.export_csv, name='export_csv'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),
    
    # Real-time updates
    path('realtime-stats/', views.realtime_stats, name='realtime_stats'),
    
    # Alerts and notifications
    path('alerts/', views.alerts_list, name='alerts_list'),
    path('alerts/<int:alert_id>/resolve/', views.resolve_alert, name='resolve_alert'),
]
