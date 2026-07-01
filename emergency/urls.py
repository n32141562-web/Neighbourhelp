from django.urls import path
from . import views

urlpatterns = [
    # Requests
    path('emergency/create/', views.create_request_view, name='create_request'),
    path('emergency/my-requests/', views.my_requests_view, name='my_requests'),
    path('emergency/request/<int:pk>/', views.request_detail_view, name='request_detail'),
    path('emergency/request/<int:pk>/edit/', views.edit_request_view, name='edit_request'),
    path('emergency/request/<int:pk>/delete/', views.delete_request_view, name='delete_request'),
    path('emergency/request/<int:pk>/resolve/', views.resolve_request_view, name='resolve_request'),
    
    # Help system
    path('emergency/nearby/', views.nearby_requests_view, name='nearby_requests'),
    path('emergency/request/<int:pk>/help/', views.offer_help_view, name='offer_help'),
    path('emergency/help/<int:offer_pk>/accept/', views.accept_help_view, name='accept_help'),
    path('emergency/help/<int:offer_pk>/decline/', views.decline_help_view, name='decline_help'),
    
    # Notifications
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/<int:pk>/read/', views.mark_notification_read_view, name='mark_notification_read'),
    path('notifications/read-all/', views.mark_all_notifications_read_view, name='mark_all_notifications_read'),
    
    # Activity
    path('activity/', views.activity_view, name='activity'),

    # Reports
    path('emergency/request/<int:pk>/report/', views.report_request_view, name='report_request'),
]
