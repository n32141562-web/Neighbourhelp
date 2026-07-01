from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.models import User
from .models import EmergencyRequest, HelpOffer, Notification
from .forms import EmergencyRequestForm, HelpOfferForm

# Helper to create notification
def create_notification(user, title, message, notif_type, link=""):
    Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notif_type=notif_type,
        link=link
    )

# ─── Emergency Views ──────────────────────────────────────────────────────────

@login_required
def create_request_view(request):
    if request.method == 'POST':
        form = EmergencyRequestForm(request.POST)
        if form.is_valid():
            emergency = form.save(commit=False)
            emergency.requester = request.user
            emergency.save()
            
            # Send notification to other neighbours (all other users in system)
            other_users = User.objects.exclude(id=request.user.id)
            notif_msg = f"{request.user.username} posted a {emergency.get_emergency_type_display()} emergency at {emergency.location}."
            for user in other_users:
                create_notification(
                    user=user,
                    title="🚨 Emergency Request Nearby",
                    message=notif_msg,
                    notif_type='request',
                    link=f"/emergency/request/{emergency.id}/"
                )
                
            messages.success(request, "Emergency request created successfully! Keep safe. 🚨")
            return redirect('my_requests')
        else:
            messages.error(request, "Please check the form input errors.")
    else:
        form = EmergencyRequestForm()
    
    return render(request, 'emergency/create_request.html', {'form': form})

@login_required
def my_requests_view(request):
    requests_list = EmergencyRequest.objects.filter(requester=request.user)
    return render(request, 'emergency/my_requests.html', {'requests_list': requests_list})

@login_required
def request_detail_view(request, pk):
    emergency = get_object_or_404(EmergencyRequest, pk=pk)
    # Check if this user has already offered help
    user_offer = HelpOffer.objects.filter(request=emergency, helper=request.user).first()
    
    # Process help offer form if not requester and didn't offer help yet
    help_form = None
    if emergency.requester != request.user and not user_offer:
        help_form = HelpOfferForm()

    offers = emergency.help_offers.all()
    
    return render(request, 'emergency/request_detail.html', {
        'emergency': emergency,
        'user_offer': user_offer,
        'help_form': help_form,
        'offers': offers
    })

@login_required
def edit_request_view(request, pk):
    emergency = get_object_or_404(EmergencyRequest, pk=pk, requester=request.user)
    if emergency.status == 'resolved':
        messages.error(request, "Resolved requests cannot be edited.")
        return redirect('request_detail', pk=pk)
        
    if request.method == 'POST':
        form = EmergencyRequestForm(request.POST, instance=emergency)
        if form.is_valid():
            form.save()
            messages.success(request, "Emergency request updated successfully! ✅")
            return redirect('request_detail', pk=pk)
    else:
        form = EmergencyRequestForm(instance=emergency)
        
    return render(request, 'emergency/edit_request.html', {'form': form, 'emergency': emergency})

@login_required
def delete_request_view(request, pk):
    emergency = get_object_or_404(EmergencyRequest, pk=pk, requester=request.user)
    if request.method == 'POST':
        emergency.delete()
        messages.success(request, "Emergency request deleted successfully.")
        return redirect('my_requests')
    return render(request, 'emergency/delete_confirm.html', {'emergency': emergency})

@login_required
def resolve_request_view(request, pk):
    emergency = get_object_or_404(EmergencyRequest, pk=pk, requester=request.user)
    if request.method == 'POST':
        emergency.status = 'resolved'
        emergency.resolved_at = timezone.now()
        emergency.save()
        
        # Notify helper who was accepted
        accepted_helper = emergency.accepted_help
        if accepted_helper:
            create_notification(
                user=accepted_helper.helper,
                title="✅ Request Resolved",
                message=f"{request.user.username} marked the emergency request as resolved. Thank you for your help!",
                notif_type='resolved',
                link=f"/emergency/request/{emergency.id}/"
            )
            
        messages.success(request, "Emergency marked as resolved. Glad you are safe! ✅")
        return redirect('request_detail', pk=pk)
    return redirect('request_detail', pk=pk)

# ─── Help System Views ────────────────────────────────────────────────────────

@login_required
def nearby_requests_view(request):
    # Get requests that are not resolved, not posted by current user, and approved by admin
    requests_list = EmergencyRequest.objects.exclude(requester=request.user).exclude(status='resolved').filter(is_approved=True)
    return render(request, 'emergency/nearby_requests.html', {'requests_list': requests_list})

@login_required
def offer_help_view(request, pk):
    emergency = get_object_or_404(EmergencyRequest, pk=pk)
    if emergency.requester == request.user:
        messages.error(request, "You cannot offer help to your own emergency request.")
        return redirect('request_detail', pk=pk)
        
    if HelpOffer.objects.filter(request=emergency, helper=request.user).exists():
        messages.warning(request, "You have already offered help for this request.")
        return redirect('request_detail', pk=pk)
        
    if request.method == 'POST':
        form = HelpOfferForm(request.POST)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.request = emergency
            offer.helper = request.user
            offer.save()
            
            # Notify requester
            create_notification(
                user=emergency.requester,
                title="🤝 Help Offered",
                message=f"{request.user.username} has offered to help you. Message: {offer.message}",
                notif_type='help',
                link=f"/emergency/request/{emergency.id}/"
            )
            
            messages.success(request, "Your help offer has been sent to the neighbour! Thank you. ❤️")
            return redirect('request_detail', pk=pk)
            
    return redirect('request_detail', pk=pk)

@login_required
def accept_help_view(request, offer_pk):
    offer = get_object_or_404(HelpOffer, pk=offer_pk, request__requester=request.user)
    emergency = offer.request
    
    if request.method == 'POST':
        # Accept this offer
        offer.status = 'accepted'
        offer.save()
        
        # Decline other pending offers for this request
        emergency.help_offers.exclude(pk=offer.pk).update(status='declined')
        
        # Change status of request to in progress
        emergency.status = 'in_progress'
        emergency.save()
        
        # Notify helper
        create_notification(
            user=offer.helper,
            title="💖 Help Offer Accepted",
            message=f"{request.user.username} accepted your offer to help! You can now contact them. Location: {emergency.location}",
            notif_type='accepted',
            link=f"/emergency/request/{emergency.id}/"
        )
        
        # Notify others whose offers were declined
        declined_offers = emergency.help_offers.filter(status='declined')
        for dec in declined_offers:
            create_notification(
                user=dec.helper,
                title="ℹ️ Help Offer Declined",
                message=f"{request.user.username} has accepted another helper for this request. Thank you for offering!",
                notif_type='help',
                link=f"/emergency/request/{emergency.id}/"
            )
            
        messages.success(request, f"You accepted help from {offer.helper.username}.")
        return redirect('request_detail', pk=emergency.pk)
        
    return redirect('request_detail', pk=emergency.pk)

@login_required
def decline_help_view(request, offer_pk):
    offer = get_object_or_404(HelpOffer, pk=offer_pk, request__requester=request.user)
    emergency = offer.request
    
    if request.method == 'POST':
        offer.status = 'declined'
        offer.save()
        
        # Notify helper
        create_notification(
            user=offer.helper,
            title="❌ Help Offer Declined",
            message=f"{request.user.username} declined your help offer.",
            notif_type='help',
            link=f"/emergency/request/{emergency.id}/"
        )
        
        messages.info(request, "Help offer declined.")
        return redirect('request_detail', pk=emergency.pk)
        
    return redirect('request_detail', pk=emergency.pk)

# ─── Notification Views ───────────────────────────────────────────────────────

@login_required
def notifications_view(request):
    notifs = request.user.notifications.all()
    return render(request, 'notifications/notifications.html', {'notifications_list': notifs})

@login_required
def mark_notification_read_view(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save()
    if notif.link:
        return redirect(notif.link)
    return redirect('notifications')

@login_required
def mark_all_notifications_read_view(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect('notifications')


@login_required
def activity_view(request):
    requests_history = EmergencyRequest.objects.filter(requester=request.user)
    help_history = HelpOffer.objects.filter(helper=request.user)
    return render(request, 'emergency/activity.html', {
        'requests_history': requests_history,
        'help_history': help_history
    })


# ─── Report Request View ──────────────────────────────────────────────────────

@login_required
def report_request_view(request, pk):
    from .models import Report, REPORT_REASONS
    emergency = get_object_or_404(EmergencyRequest, pk=pk)

    # Cannot report own request
    if emergency.requester == request.user:
        messages.error(request, "You cannot report your own emergency request.")
        return redirect('request_detail', pk=pk)

    # Check for duplicate report
    if Report.objects.filter(reporter=request.user, request=emergency).exists():
        messages.warning(request, "You have already reported this request. It is under admin review.")
        return redirect('request_detail', pk=pk)

    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        description = request.POST.get('description', '').strip()
        valid_reasons = [r[0] for r in REPORT_REASONS]

        if reason not in valid_reasons:
            messages.error(request, "Please select a valid report reason.")
            return redirect('request_detail', pk=pk)

        Report.objects.create(
            reporter=request.user,
            request=emergency,
            reason=reason,
            description=description,
        )
        messages.success(request, "Thank you. Your report has been submitted for admin review. 🛡️")
        return redirect('request_detail', pk=pk)

    return redirect('request_detail', pk=pk)


