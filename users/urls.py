from django.urls import path
from . import views
from . import admin_views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),

    # Custom Admin Dashboard Command Center
    path('admin-dashboard/login/', admin_views.admin_login_view, name='admin_login'),
    path('admin-dashboard/', admin_views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-dashboard/users/', admin_views.admin_users_view, name='admin_users'),
    path('admin-dashboard/users/<int:user_id>/toggle/', admin_views.admin_toggle_user_view, name='admin_toggle_user'),
    path('admin-dashboard/users/<int:user_id>/delete/', admin_views.admin_delete_user_view, name='admin_delete_user'),
    path('admin-dashboard/broadcast/', admin_views.admin_system_broadcast_view, name='admin_system_broadcast'),

    # Request Management Admin Panel
    path('admin-dashboard/requests/', admin_views.admin_requests_view, name='admin_requests'),
    path('admin-dashboard/requests/<int:pk>/approve/', admin_views.admin_toggle_request_approval_view, name='admin_toggle_request_approval'),
    path('admin-dashboard/requests/<int:pk>/status/', admin_views.admin_update_request_status_view, name='admin_update_request_status'),
    path('admin-dashboard/requests/<int:pk>/delete/', admin_views.admin_delete_request_view, name='admin_delete_request'),

    # Reports & Complaints Admin Panel
    path('admin-dashboard/reports/', admin_views.admin_reports_view, name='admin_reports'),
    path('admin-dashboard/reports/<int:pk>/dismiss/', admin_views.admin_dismiss_report_view, name='admin_dismiss_report'),
    path('admin-dashboard/reports/<int:pk>/delete-request/', admin_views.admin_delete_reported_request_view, name='admin_delete_reported_request'),

    # Notifications Admin Panel
    path('admin-dashboard/notifications/', admin_views.admin_notifications_view, name='admin_notifications'),
    path('admin-dashboard/notifications/announce/', admin_views.admin_send_announcement_view, name='admin_send_announcement'),
    path('admin-dashboard/notifications/alert/', admin_views.admin_send_emergency_alert_view, name='admin_send_emergency_alert'),
]
