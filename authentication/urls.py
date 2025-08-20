from django.urls import path
from . import views

app_name = 'authentication'

urlpatterns = [
    # Landing page
    path('', views.landing_page, name='landing'),
    
    # API endpoints
    path('register/citizen/', views.citizen_register, name='citizen_register'),
    path('register/government/', views.government_register, name='government_register'),
    path('login/citizen/', views.citizen_login, name='citizen_login'),
    path('login/government/', views.government_login, name='government_login'),
    path('logout/', views.logout_view, name='logout'),
    
    # OTP endpoints
    path('send-otp/', views.send_otp, name='send_otp'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    
    # Profile endpoints
    path('profile/', views.user_profile, name='profile'),
    path('profile/update/', views.update_profile, name='update_profile'),
]
