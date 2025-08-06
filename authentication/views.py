from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView, 
    PasswordResetDoneView, PasswordResetConfirmView, 
    PasswordResetCompleteView
)
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.models import User
from .forms import (
    CustomUserCreationForm, CustomAuthenticationForm,
    CustomPasswordResetForm, CustomSetPasswordForm
)

class CustomLoginView(LoginView):
    """Custom login view with enhanced styling and error handling"""
    form_class = CustomAuthenticationForm
    template_name = 'authentication/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('dashboard')
    
    def form_invalid(self, form):
        messages.error(self.request, 'Invalid username or password. Please try again.')
        return super().form_invalid(form)

class CustomRegisterView(CreateView):
    """Custom registration view with enhanced validation and user feedback"""
    form_class = CustomUserCreationForm
    template_name = 'authentication/register.html'
    success_url = reverse_lazy('dashboard')
    redirect_authenticated_user = True
    
    def form_valid(self, form):
        response = super().form_valid(form)
        # Log the user in after successful registration
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(username=username, password=password)
        if user:
            login(self.request, user)
            messages.success(self.request, f'Welcome to Lushlyrics, {user.first_name}! Your account has been created successfully.')
        return response
    
    def form_invalid(self, form):
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f'{field.title()}: {error}')
        return super().form_invalid(form)

class CustomPasswordResetView(PasswordResetView):
    """Custom password reset view with enhanced styling"""
    form_class = CustomPasswordResetForm
    template_name = 'authentication/password_reset.html'
    email_template_name = 'authentication/password_reset_email.html'
    subject_template_name = 'authentication/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')
    
    def form_valid(self, form):
        messages.info(self.request, 'Password reset instructions have been sent to your email address.')
        return super().form_valid(form)

class CustomPasswordResetDoneView(PasswordResetDoneView):
    """Custom password reset done view"""
    template_name = 'authentication/password_reset_done.html'

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Custom password reset confirm view with enhanced styling"""
    form_class = CustomSetPasswordForm
    template_name = 'authentication/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')
    
    def form_valid(self, form):
        messages.success(self.request, 'Your password has been reset successfully. You can now log in with your new password.')
        return super().form_valid(form)

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """Custom password reset complete view"""
    template_name = 'authentication/password_reset_complete.html'

@login_required
def dashboard(request):
    """Dashboard view for authenticated users"""
    user = request.user
    context = {
        'user': user,
        'full_name': f"{user.first_name} {user.last_name}",
        'email': user.email,
        'date_joined': user.date_joined.strftime('%B %d, %Y'),
    }
    return render(request, 'authentication/dashboard.html', context)

@login_required
def profile(request):
    """User profile view"""
    user = request.user
    context = {
        'user': user,
        'full_name': f"{user.first_name} {user.last_name}",
        'email': user.email,
        'date_joined': user.date_joined.strftime('%B %d, %Y'),
        'last_login': user.last_login.strftime('%B %d, %Y at %I:%M %p') if user.last_login else 'Never',
    }
    return render(request, 'authentication/profile.html', context)

def custom_logout(request):
    """Custom logout view with user feedback"""
    if request.user.is_authenticated:
        username = request.user.username
        logout(request)
        messages.success(request, f'You have been successfully logged out. Come back soon, {username}!')
    return redirect('login')

def home(request):
    """Home page view - redirects to login if not authenticated"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')
