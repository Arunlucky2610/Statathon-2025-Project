from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, CitizenProfile, OTPVerification

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin interface for CustomUser"""
    list_display = ('username', 'first_name', 'last_name', 'user_type', 'mobile_number', 'is_mobile_verified', 'date_joined')
    list_filter = ('user_type', 'is_mobile_verified', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'mobile_number', 'government_id')
    ordering = ('-date_joined',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('user_type', 'mobile_number', 'government_id', 'is_mobile_verified')
        }),
    )

@admin.register(CitizenProfile)
class CitizenProfileAdmin(admin.ModelAdmin):
    """Admin interface for CitizenProfile"""
    list_display = ('user', 'state', 'area_type', 'age_group', 'gender', 'created_at')
    list_filter = ('state', 'area_type', 'age_group', 'gender', 'created_at')
    search_fields = ('user__first_name', 'user__last_name', 'user__mobile_number', 'occupation', 'education_level')
    ordering = ('-created_at',)
    
    readonly_fields = ('created_at',)

@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    """Admin interface for OTPVerification"""
    list_display = ('mobile_number', 'otp_code', 'is_verified', 'created_at', 'expires_at')
    list_filter = ('is_verified', 'created_at')
    search_fields = ('mobile_number',)
    ordering = ('-created_at',)
    
    readonly_fields = ('created_at',)
