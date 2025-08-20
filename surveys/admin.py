from django.contrib import admin
from .models import Survey, SurveyResponse, SurveySession

@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    """Admin interface for Survey"""
    list_display = ('title', 'question_type', 'is_active', 'order', 'created_at')
    list_filter = ('question_type', 'is_active', 'created_at')
    search_fields = ('title', 'description')
    ordering = ('order', '-created_at')
    
    readonly_fields = ('created_at',)

@admin.register(SurveyResponse)
class SurveyResponseAdmin(admin.ModelAdmin):
    """Admin interface for SurveyResponse"""
    list_display = ('user', 'survey', 'get_response_value', 'submitted_at')
    list_filter = ('survey', 'submitted_at')
    search_fields = ('user__first_name', 'user__last_name', 'user__mobile_number', 'survey__title')
    ordering = ('-submitted_at',)
    
    readonly_fields = ('submitted_at',)
    
    def get_response_value(self, obj):
        """Get the response value regardless of type"""
        return (
            obj.response_text or 
            obj.response_choice or 
            str(obj.response_rating) if obj.response_rating is not None else '' or
            str(obj.response_boolean) if obj.response_boolean is not None else ''
        )
    get_response_value.short_description = 'Response'

@admin.register(SurveySession)
class SurveySessionAdmin(admin.ModelAdmin):
    """Admin interface for SurveySession"""
    list_display = ('user', 'is_completed', 'completion_percentage', 'started_at', 'completed_at')
    list_filter = ('is_completed', 'started_at')
    search_fields = ('user__first_name', 'user__last_name', 'user__mobile_number')
    ordering = ('-started_at',)
    
    readonly_fields = ('started_at', 'completion_percentage')
    
    def completion_percentage(self, obj):
        """Display completion percentage"""
        return f"{obj.completion_percentage:.1f}%"
    completion_percentage.short_description = 'Completion %'
