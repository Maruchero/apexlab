from django.contrib import admin
from .models import SavedAnalysis, TelemetryAnnotation, GeneralComment


@admin.register(SavedAnalysis)
class SavedAnalysisAdmin(admin.ModelAdmin):
    list_display = ('title', 'creator', 'session_key', 'driver_1', 'driver_2', 'lap_number_1', 'lap_number_2', 'created_at')
    list_filter = ('created_at', 'creator')
    search_fields = ('title', 'session_key')
    readonly_fields = ('created_at',)


@admin.register(TelemetryAnnotation)
class TelemetryAnnotationAdmin(admin.ModelAdmin):
    list_display = ('analysis', 'timestamp', 'created_by', 'created_at')
    list_filter = ('created_at', 'created_by')
    search_fields = ('note_text', 'analysis__title')
    readonly_fields = ('created_at',)


@admin.register(GeneralComment)
class GeneralCommentAdmin(admin.ModelAdmin):
    list_display = ('analysis', 'user', 'created_at')
    list_filter = ('created_at', 'user')
    search_fields = ('text', 'analysis__title')
    readonly_fields = ('created_at',)
