from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


User = get_user_model()


class RegisterForm(forms.Form):
    first_name = forms.CharField(max_length=150, label='First name')
    last_name = forms.CharField(max_length=150, label='Last name')
    email = forms.EmailField(label='Email')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')
    password_confirm = forms.CharField(
        widget=forms.PasswordInput,
        label='Confirm password',
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if (
            User.objects.filter(email__iexact=email).exists()
            or User.objects.filter(username__iexact=email).exists()
        ):
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        confirm = cleaned.get('password_confirm')
        if password and confirm and password != confirm:
            self.add_error('password_confirm', 'Passwords do not match.')
        if password:
            try:
                validate_password(password)
            except ValidationError as exc:
                self.add_error('password', exc)
        return cleaned

    def save(self):
        email = self.cleaned_data['email']
        username = email
        if User.objects.filter(username__iexact=username).exists():
            base = email.split('@')[0][:120] or 'user'
            username = base
            suffix = 1
            while User.objects.filter(username__iexact=username).exists():
                username = f'{base}{suffix}'
                suffix += 1

        return User.objects.create_user(
            username=username,
            email=email,
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'].strip(),
            last_name=self.cleaned_data['last_name'].strip(),
        )
