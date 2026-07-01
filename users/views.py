from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.forms import PasswordResetForm
from django.core.mail import send_mail
from django.conf import settings as django_settings
from .forms import UserRegisterForm, UserLoginForm, ForgotPasswordForm, UserProfileForm
from .models import UserProfile


# ─── Auto-create profile helper ───────────────────────────────────────────────
def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


# ─── Register ─────────────────────────────────────────────────────────────────
def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            get_or_create_profile(user)
            login(request, user)
            messages.success(request, f"Welcome to NeighbourHelp, {user.username}! 🎉")
            return redirect('profile')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = UserRegisterForm()

    return render(request, 'users/register.html', {'form': form})


# ─── Login ────────────────────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            get_or_create_profile(user)
            messages.success(request, f"Welcome back, {user.username}! 👋")
            next_url = request.GET.get('next', 'profile')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm(request)

    return render(request, 'users/login.html', {'form': form})


# ─── Logout ───────────────────────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out. See you soon!")
    return redirect('login')


# ─── Forgot Password ──────────────────────────────────────────────────────────
def forgot_password_view(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # In development, print reset link to console
            try:
                user = User.objects.get(email=email)
                reset_link = f"http://127.0.0.1:8000/reset-password/{user.pk}/"
                send_mail(
                    subject="NeighbourHelp – Password Reset Request",
                    message=f"Hi {user.username},\n\nClick the link below to reset your password:\n{reset_link}\n\nIf you didn't request this, please ignore this email.",
                    from_email=django_settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=True,
                )
            except User.DoesNotExist:
                pass
            messages.success(
                request,
                "If this email is registered, a password reset link has been sent. Check your console (dev mode)."
            )
            return redirect('forgot_password')
    else:
        form = ForgotPasswordForm()

    return render(request, 'users/forgot_password.html', {'form': form})


# ─── Profile ──────────────────────────────────────────────────────────────────
@login_required
def profile_view(request):
    profile = get_or_create_profile(request.user)
    return render(request, 'users/profile.html', {'profile': profile})


# ─── Edit Profile ─────────────────────────────────────────────────────────────
@login_required
def edit_profile_view(request):
    profile = get_or_create_profile(request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Save user first/last name
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name = form.cleaned_data.get('last_name', '')
            request.user.save()
            form.save()
            messages.success(request, "Profile updated successfully! ✅")
            return redirect('profile')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = UserProfileForm(
            instance=profile,
            initial={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
            }
        )

    return render(request, 'users/edit_profile.html', {'form': form, 'profile': profile})


# ─── Home Page (Landing Page) ──────────────────────────────────────────────────
def home_view(request):
    from emergency.models import EmergencyRequest, HelpOffer
    from django.contrib.auth.models import User

    total_users = User.objects.count()
    active_emergencies = EmergencyRequest.objects.filter(status__in=['pending', 'in_progress']).count()
    resolved_emergencies = EmergencyRequest.objects.filter(status='resolved').count()
    total_offers = HelpOffer.objects.count()
    
    # Showcase active, approved alerts (anonymous location/details for landing page preview)
    latest_alerts = EmergencyRequest.objects.filter(status='pending', is_approved=True).order_by('-created_at')[:3]

    # Mock default stats in case DB is brand new
    display_users = max(total_users, 12)
    display_active = active_emergencies
    display_resolved = max(resolved_emergencies, 47)
    display_offers = max(total_offers, 34)

    context = {
        'total_users': display_users,
        'active_emergencies': display_active,
        'resolved_emergencies': display_resolved,
        'total_offers': display_offers,
        'latest_alerts': latest_alerts,
    }
    return render(request, 'home.html', context)
