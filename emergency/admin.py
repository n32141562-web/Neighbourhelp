from django.contrib import admin
from .models import EmergencyRequest, HelpOffer, Notification

@admin.register(EmergencyRequest)
class EmergencyRequestAdmin(admin.ModelAdmin):
    list_display = ('requester', 'emergency_type', 'status', 'created_at')
    list_filter = ('emergency_type', 'status', 'created_at')
    search_fields = ('requester__username', 'description', 'location')

@admin.register(HelpOffer)
class HelpOfferAdmin(admin.ModelAdmin):
    list_display = ('request', 'helper', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('helper__username', 'message')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'notif_type', 'is_read', 'created_at')
    list_filter = ('is_read', 'notif_type', 'created_at')
    search_fields = ('user__username', 'title', 'message')
