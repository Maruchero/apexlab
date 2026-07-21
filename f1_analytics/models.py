from django.db import models
from django.contrib.auth.models import User


class SavedAnalysis(models.Model):
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_analyses')
    title = models.CharField(max_length=255)
    session_key = models.CharField(max_length=255)
    driver_1 = models.IntegerField(help_text="Driver number for first driver")
    driver_2 = models.IntegerField(help_text="Driver number for second driver")
    lap_number_1 = models.IntegerField(default=1)
    lap_number_2 = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    upvotes = models.ManyToManyField(User, related_name='upvoted_analyses', blank=True)

    @property
    def total_upvotes(self):
        return self.upvotes.count()

    def __str__(self):
        return f"{self.title} (Session: {self.session_key})"

    class Meta:
        ordering = ['-created_at']


class TelemetryAnnotation(models.Model):
    analysis = models.ForeignKey(SavedAnalysis, on_delete=models.CASCADE, related_name='annotations')
    timestamp = models.FloatField(help_text="Timestamp in seconds")
    note_text = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='telemetry_annotations')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Annotation at {self.timestamp}s in {self.analysis.title}"

    class Meta:
        ordering = ['timestamp']


class GeneralComment(models.Model):
    analysis = models.ForeignKey(SavedAnalysis, on_delete=models.CASCADE, related_name='general_comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='general_comments')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.analysis.title}"

    class Meta:
        ordering = ['-created_at']
