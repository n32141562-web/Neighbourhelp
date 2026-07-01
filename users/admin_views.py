import functools
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from emergency.models import EmergencyRequest, HelpOffer, Notification
from users.models import UserProfile


# ─── Admin Check Decorator ───────────────────────────────────────────────────
def admin_required(view_func):
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('admin_login')
        if request.user.is_staff or request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access Denied: Administrator privileges required. 🚫")
        return redirect('profile')
    return _wrapped_view


# ─── Admin Login View ─────────────────────────────────────────────────────────
def admin_login_view(request):
    from django.contrib.auth import login
    from users.forms import UserLoginForm
    
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff or user.is_superuser:
                login(request, user)
                messages.success(request, f"Access Granted. Welcome back to Command Center, Admin @{user.username}! 🛡️")
                next_url = request.GET.get('next', 'admin_dashboard')
                return redirect(next_url)
            else:
                messages.error(request, "Access Denied: You do not have administrator privileges. 🚫")
                return redirect('admin_login')
        else:
            messages.error(request, "Invalid administrator credentials.")
    else:
        form = UserLoginForm(request)

    return render(request, 'admin_dashboard/login.html', {'form': form})


# ─── Admin Dashboard View ─────────────────────────────────────────────────────
@login_required
@admin_required
def admin_dashboard_view(request):
    total_users = User.objects.count()
    total_requests = EmergencyRequest.objects.count()
    active_requests = EmergencyRequest.objects.filter(status__in=['pending', 'in_progress']).count()
    resolved_requests = EmergencyRequest.objects.filter(status='resolved').count()
    total_offers = HelpOffer.objects.count()

    # Dynamic metrics
    resolved_rate = 0
    if total_requests > 0:
        resolved_rate = round((resolved_requests / total_requests) * 100, 1)

    # Tables data
    recent_users = User.objects.order_by('-date_joined')[:5]
    recent_requests = EmergencyRequest.objects.order_by('-created_at')[:5]

    context = {
        'total_users': total_users,
        'total_requests': total_requests,
        'active_requests': active_requests,
        'resolved_requests': resolved_requests,
        'total_offers': total_offers,
        'resolved_rate': resolved_rate,
        'recent_users': recent_users,
        'recent_requests': recent_requests,
    }
    return render(request, 'admin_dashboard/dashboard.html', context)


# ─── Admin User Management View ────────────────────────────────────────────────
@login_required
@admin_required
def admin_users_view(request):
    query = request.GET.get('q', '').strip()
    users_list = User.objects.all().order_by('-date_joined')

    if query:
        users_list = users_list.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    context = {
        'users_list': users_list,
        'query': query,
    }
    return render(request, 'admin_dashboard/users.html', context)


# ─── Admin Toggle User Active Status ──────────────────────────────────────────
@login_required
@admin_required
def admin_toggle_user_view(request, user_id):
    if request.method == 'POST':
        user_to_toggle = get_object_or_404(User, pk=user_id)
        
        # Prevent self-ban
        if user_to_toggle == request.user:
            messages.error(request, "Safety Lock: You cannot ban/deactivate your own administrator account!")
            return redirect('admin_users')

        user_to_toggle.is_active = not user_to_toggle.is_active
        user_to_toggle.save()

        status_text = "activated" if user_to_toggle.is_active else "banned / suspended"
        messages.success(request, f"User @{user_to_toggle.username} has been successfully {status_text}! ✅")
        
        # If user was deactivated, send notification logic can be skipped as they can't log in
        return redirect('admin_users')
        
    return redirect('admin_users')


# ─── Admin System Broadcast View ──────────────────────────────────────────────
@login_required
@admin_required
def admin_system_broadcast_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        message = request.POST.get('message', '').strip()

        if not title or not message:
            messages.error(request, "Broadcast Failed: Title and Message cannot be empty.")
            return redirect('admin_dashboard')

        # Broadcast system notification to all active users
        active_users = User.objects.filter(is_active=True)
        for user in active_users:
            Notification.objects.create(
                user=user,
                title=f"📢 System Notice: {title}",
                message=message,
                notif_type='system',
                link='/'  # Navigate to landing/home page
            )

        messages.success(request, f"System Broadcast announcement successfully sent to {active_users.count()} neighbours! 📢")
        return redirect('admin_dashboard')
        
    return redirect('admin_dashboard')


# ─── Admin Delete User Account ───────────────────────────────────────────────
@login_required
@admin_required
def admin_delete_user_view(request, user_id):
    if request.method == 'POST':
        user_to_delete = get_object_or_404(User, pk=user_id)
        
        # Prevent self-deletion
        if user_to_delete == request.user:
            messages.error(request, "Safety Lock: You cannot delete your own administrator account!")
            return redirect('admin_users')

        username = user_to_delete.username
        user_to_delete.delete()
        
        messages.success(request, f"Resident account @{username} has been permanently deleted from NeighbourHelp. 🗑️")
        return redirect('admin_users')
        
    return redirect('admin_users')


# ─── Admin Request Management Views ───────────────────────────────────────────
@login_required
@admin_required
def admin_requests_view(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    type_filter = request.GET.get('type', '').strip()

    requests_list = EmergencyRequest.objects.all().order_by('-created_at')

    # Apply search query
    if query:
        requests_list = requests_list.filter(
            Q(location__icontains=query) |
            Q(description__icontains=query) |
            Q(requester__username__icontains=query)
        )

    # Apply filters
    if status_filter:
        requests_list = requests_list.filter(status=status_filter)
    if type_filter:
        requests_list = requests_list.filter(emergency_type=type_filter)

    from emergency.models import EMERGENCY_TYPES, STATUS_CHOICES
    
    context = {
        'requests_list': requests_list,
        'query': query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'emergency_types': EMERGENCY_TYPES,
        'status_choices': STATUS_CHOICES,
    }
    return render(request, 'admin_dashboard/requests.html', context)


@login_required
@admin_required
def admin_toggle_request_approval_view(request, pk):
    if request.method == 'POST':
        emergency = get_object_or_404(EmergencyRequest, pk=pk)
        emergency.is_approved = not emergency.is_approved
        emergency.save()

        status_text = "Approved & Verified" if emergency.is_approved else "Suspended / Hidden"
        messages.success(request, f"Emergency Request #{emergency.id} status updated to: {status_text}! ✅")
        
    return redirect('admin_requests')


@login_required
@admin_required
def admin_update_request_status_view(request, pk):
    if request.method == 'POST':
        emergency = get_object_or_404(EmergencyRequest, pk=pk)
        new_status = request.POST.get('status', '').strip()
        
        from emergency.models import STATUS_CHOICES
        valid_statuses = [choice[0] for choice in STATUS_CHOICES]
        
        if new_status in valid_statuses:
            emergency.status = new_status
            if new_status == 'resolved' and not emergency.resolved_at:
                emergency.resolved_at = timezone.now()
            emergency.save()
            messages.success(request, f"Request #{emergency.id} status successfully changed to: {emergency.get_status_display()}! ✅")
        else:
            messages.error(request, "Invalid status choice selected.")
            
    return redirect('admin_requests')


@login_required
@admin_required
def admin_delete_request_view(request, pk):
    if request.method == 'POST':
        emergency = get_object_or_404(EmergencyRequest, pk=pk)
        request_id = emergency.id
        emergency.delete()
        messages.success(request, f"Emergency request #{request_id} has been permanently deleted from system. 🗑️")
        
    return redirect('admin_requests')


# ─── Admin Reports & Complaints Views ─────────────────────────────────────────

@login_required
@admin_required
def admin_reports_view(request):
    from emergency.models import Report
    filter_status = request.GET.get('status', '').strip()  # 'open' or 'resolved'
    query = request.GET.get('q', '').strip()

    reports_list = Report.objects.select_related('reporter', 'request', 'request__requester').all()

    if filter_status == 'open':
        reports_list = reports_list.filter(is_resolved=False)
    elif filter_status == 'resolved':
        reports_list = reports_list.filter(is_resolved=True)

    if query:
        reports_list = reports_list.filter(
            Q(reporter__username__icontains=query) |
            Q(request__location__icontains=query) |
            Q(request__requester__username__icontains=query)
        )

    open_count = Report.objects.filter(is_resolved=False).count()

    context = {
        'reports_list': reports_list,
        'filter_status': filter_status,
        'query': query,
        'open_count': open_count,
    }
    return render(request, 'admin_dashboard/reports.html', context)


@login_required
@admin_required
def admin_dismiss_report_view(request, pk):
    from emergency.models import Report
    if request.method == 'POST':
        report = get_object_or_404(Report, pk=pk)
        report.is_resolved = True
        report.save()
        messages.success(request, f"Report #{report.id} dismissed. No action taken. ✅")
    return redirect('admin_reports')


@login_required
@admin_required
def admin_delete_reported_request_view(request, pk):
    from emergency.models import Report
    if request.method == 'POST':
        report = get_object_or_404(Report, pk=pk)
        emergency = report.request
        request_id = emergency.id
        requester_name = emergency.requester.username
        emergency.delete()  # cascades: deletes all related reports too
        messages.success(request, f"Fake request #{request_id} by @{requester_name} has been permanently removed. 🗑️")
    return redirect('admin_reports')


# ─── Admin Notifications Center Views ─────────────────────────────────────────

@login_required
@admin_required
def admin_notifications_view(request):
    recent_broadcasts = Notification.objects.filter(notif_type__in=['system', 'emergency']).order_by('-created_at')[:20]
    total_sent = Notification.objects.filter(notif_type__in=['system', 'emergency']).values('title').distinct().count()
    active_users_count = User.objects.filter(is_active=True).count()

    context = {
        'recent_broadcasts': recent_broadcasts,
        'total_sent': total_sent,
        'active_users_count': active_users_count,
    }
    return render(request, 'admin_dashboard/notifications.html', context)


@login_required
@admin_required
def admin_send_announcement_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        message = request.POST.get('message', '').strip()

        if not title or not message:
            messages.error(request, "Announcement Failed: Title and Message cannot be empty.")
            return redirect('admin_notifications')

        active_users = User.objects.filter(is_active=True)
        for user in active_users:
            Notification.objects.create(
                user=user,
                title=f"📢 {title}",
                message=message,
                notif_type='system',
                link='/'
            )

        messages.success(request, f"📢 Announcement sent to {active_users.count()} active residents!")
        return redirect('admin_notifications')

    return redirect('admin_notifications')


@login_required
@admin_required
def admin_send_emergency_alert_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        message = request.POST.get('message', '').strip()
        location = request.POST.get('location', '').strip()

        if not title or not message:
            messages.error(request, "Emergency Alert Failed: Title and Message are required.")
            return redirect('admin_notifications')

        location_note = f" | 📍 {location}" if location else ""
        active_users = User.objects.filter(is_active=True)
        for user in active_users:
            Notification.objects.create(
                user=user,
                title=f"🚨 EMERGENCY ALERT: {title}",
                message=f"{message}{location_note}",
                notif_type='emergency',
                link='/emergency/nearby/'
            )

        messages.success(request, f"🚨 Emergency Alert broadcast to {active_users.count()} residents!")
        return redirect('admin_notifications')

    return redirect('admin_notifications')

