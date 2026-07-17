from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    """Form registrasi admin RTWNet."""

    nama_lengkap = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'cth. Budi Santoso',
            'autocomplete': 'name',
        })
    )
    nomor_hp = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'placeholder': '08xx-xxxx-xxxx',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'placeholder': 'nama@email.com',
            'autocomplete': 'email',
        })
    )
    nama_wilayah = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'cth. RTWNet — RW.04 Blok C',
        })
    )

    class Meta:
        model = User
        fields = ['nama_lengkap', 'nomor_hp', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Minimal 8 karakter',
            'autocomplete': 'new-password',
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Ulangi kata sandi',
            'autocomplete': 'new-password',
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        nama_parts = self.cleaned_data['nama_lengkap'].split()
        user.first_name = nama_parts[0] if nama_parts else ''
        user.last_name = ' '.join(nama_parts[1:]) if len(nama_parts) > 1 else ''
        user.email = self.cleaned_data['email']
        user.username = self.cleaned_data['email'].split('@')[0]
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    """Form login."""

    email = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Email atau username',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Kata sandi',
            'autocomplete': 'current-password',
        })
    )
