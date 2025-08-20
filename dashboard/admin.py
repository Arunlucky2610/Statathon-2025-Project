from django.contrib import admin
from .models import AnalyticsSnapshot, DashboardLog, Alert

@admin.register(AnalyticsSnapshot)
class AnalyticsSnapshotAdmin(admin.ModelAdmin):
    """Admin interface for AnalyticsSnapshot"""
    list_display = ('created_at', 'total_citizens', 'total_responses', 'completion_rate')
    list_filter = ('created_at',)
    ordering = ('-created_at',)
    
    readonly_fields = ('created_at',)

@admin.register(DashboardLog)
class DashboardLogAdmin(admin.ModelAdmin):
    """Admin interface for DashboardLog"""
    list_display = ('officer', 'accessed_at', 'session_duration')
    list_filter = ('accessed_at',)
    search_fields = ('officer__first_name', 'officer__last_name', 'officer__government_id')
    ordering = ('-accessed_at',)
    
    readonly_fields = ('accessed_at',)

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    """Admin interface for Alert"""
    list_display = ('title', 'alert_type', 'priority', 'is_resolved', 'created_at', 'resolved_by')
    list_filter = ('alert_type', 'priority', 'is_resolved', 'created_at')
    search_fields = ('title', 'description')
    ordering = ('-created_at',)
    
    readonly_fields = ('created_at',)
    
    actions = ['mark_as_resolved']
    
    def mark_as_resolved(self, request, queryset):
        """Mark selected alerts as resolved"""
        from django.utils import timezone
        
        updated = queryset.update(
            is_resolved=True,
            resolved_at=timezone.now(),
            resolved_by=request.user
        )
        self.message_user(request, f'{updated} alerts marked as resolved.')
    
    mark_as_resolved.short_description = "Mark selected alerts as resolved"
