from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import RegisterForm, LoginForm


def register_view(request):
    """Halaman registrasi admin baru."""
    if request.user.is_authenticated:
        return redirect('overview')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Akun berhasil dibuat! Selamat datang di RTWNet.')
            return redirect('overview')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Halaman login."""
    if request.user.is_authenticated:
        return redirect('overview')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['email']
            password = form.cleaned_data['password']

            # Try authenticating with username first, then email
            user = authenticate(request, username=username, password=password)
            if user is None:
                # Try finding user by email
                from django.contrib.auth.models import User
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None

            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'overview')
                return redirect(next_url)
            else:
                messages.error(request, 'Email/username atau kata sandi salah.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Logout dan redirect ke halaman awal (landing)."""
    logout(request)
    messages.success(request, 'Anda telah berhasil keluar dari sistem RTWNet.')
    return redirect('landing')
