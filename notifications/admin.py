from django.contrib import admin
from .models import Notification, Message, SOS, Rating


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'type', 'title', 'is_read', 'sent_at']
    list_filter = ['type', 'is_read', 'sent_at']
    search_fields = ['user__email', 'title', 'message']
    readonly_fields = ['sent_at', 'read_at', 'created_at']
    date_hierarchy = 'sent_at'
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user', 'type')
        }),
        ('Contenu', {
            'fields': ('title', 'message')
        }),
        ('État', {
            'fields': ('is_read', 'sent_at', 'read_at')
        }),
        ('Références', {
            'fields': ('ride', 'delivery'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender', 'recipient', 'is_read', 'sent_at']
    list_filter = ['is_read', 'sent_at']
    search_fields = ['sender__email', 'recipient__email', 'content']
    readonly_fields = ['sent_at', 'read_at']
    date_hierarchy = 'sent_at'
    
    fieldsets = (
        ('Correspondants', {
            'fields': ('sender', 'recipient')
        }),
        ('Message', {
            'fields': ('content', 'ride')
        }),
        ('État', {
            'fields': ('is_read', 'sent_at', 'read_at')
        }),
    )


@admin.register(SOS)
class SOSAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'triggered_at', 'resolved_at']
    list_filter = ['status', 'triggered_at']
    search_fields = ['user__email', 'description']
    readonly_fields = ['triggered_at', 'resolved_at', 'created_at', 'updated_at']
    date_hierarchy = 'triggered_at'
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user', 'location', 'status')
        }),
        ('Détails', {
            'fields': ('description', 'ride', 'delivery')
        }),
        ('Dates', {
            'fields': ('triggered_at', 'resolved_at')
        }),
        ('Résolution', {
            'fields': ('responder', 'resolution_notes'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['id', 'rater', 'rated', 'score', 'rating_type', 'created_at']
    list_filter = ['score', 'rating_type', 'created_at']
    search_fields = ['rater__email', 'rated__email', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Évaluation', {
            'fields': ('rater', 'rated', 'rating_type', 'score')
        }),
        ('Commentaire', {
            'fields': ('comment',)
        }),
        ('Critères', {
            'fields': ('punctuality', 'courtesy', 'safety', 'vehicle_condition'),
            'classes': ('collapse',)
        }),
        ('Références', {
            'fields': ('ride', 'delivery'),
            'classes': ('collapse',)
        }),
    )
