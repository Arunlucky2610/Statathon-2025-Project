from django.db import models
from authentication.models import CustomUser

class Survey(models.Model):
    """Model for survey questions"""
    QUESTION_TYPES = (
        ('text', 'Text Input'),
        ('choice', 'Multiple Choice'),
        ('rating', 'Rating Scale'),
        ('boolean', 'Yes/No'),
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='text')
    choices = models.JSONField(null=True, blank=True)  # For multiple choice questions
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return self.title

class SurveyResponse(models.Model):
    """Model to store survey responses from citizens"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='survey_responses')
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='responses')
    response_text = models.TextField(null=True, blank=True)
    response_choice = models.CharField(max_length=200, null=True, blank=True)
    response_rating = models.IntegerField(null=True, blank=True)
    response_boolean = models.BooleanField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'survey']  # One response per user per survey
    
    def __str__(self):
        return f"{self.user.username} - {self.survey.title}"

class SurveySession(models.Model):
    """Model to track survey completion sessions"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='survey_sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    total_questions = models.IntegerField(default=0)
    answered_questions = models.IntegerField(default=0)
    
    def __str__(self):
        status = "Completed" if self.is_completed else "In Progress"
        return f"{self.user.username} - {status}"
    
    @property
    def completion_percentage(self):
        if self.total_questions == 0:
            return 0
        return (self.answered_questions / self.total_questions) * 100
