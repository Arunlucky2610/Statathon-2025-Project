from django.db import models
from authentication.models import CustomUser

class AnalyticsSnapshot(models.Model):
    """Model to store analytics snapshots for dashboard"""
    created_at = models.DateTimeField(auto_now_add=True)
    total_citizens = models.IntegerField(default=0)
    total_responses = models.IntegerField(default=0)
    completion_rate = models.FloatField(default=0.0)
    
    # State-wise data (stored as JSON)
    state_wise_data = models.JSONField(default=dict)
    
    # Age group data
    age_group_data = models.JSONField(default=dict)
    
    # Urban vs Rural data
    area_type_data = models.JSONField(default=dict)
    
    # Gender distribution
    gender_data = models.JSONField(default=dict)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Analytics - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class DashboardLog(models.Model):
    """Model to log dashboard access by government officers"""
    officer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='dashboard_logs')
    accessed_at = models.DateTimeField(auto_now_add=True)
    session_duration = models.DurationField(null=True, blank=True)
    actions_performed = models.JSONField(default=list)  # Track what officer did
    
    def __str__(self):
        return f"{self.officer.username} - {self.accessed_at.strftime('%Y-%m-%d %H:%M')}"

class Alert(models.Model):
    """Model for system alerts and notifications"""
    ALERT_TYPES = (
        ('low_response', 'Low Response Rate'),
        ('system_error', 'System Error'),
        ('data_anomaly', 'Data Anomaly'),
        ('security', 'Security Alert'),
    )
    
    PRIORITY_LEVELS = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    )
    
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS, default='medium')
    title = models.CharField(max_length=200)
    description = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        status = "Resolved" if self.is_resolved else "Active"
        return f"{self.title} ({status})"
