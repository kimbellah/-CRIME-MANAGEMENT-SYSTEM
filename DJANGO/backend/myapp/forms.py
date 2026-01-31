from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import UserProfile, CrimeReport
from django.contrib.auth.models import User


class SignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    role = forms.ChoiceField(choices=[
        ("admin", "Admin"),
        ("police", "Police"),
        ("citizen", "Citizen"),
    ])

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match!")

        return cleaned_data

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Username"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))

class CrimeReportForm(forms.ModelForm):
    class Meta:
        model = CrimeReport
        fields = ['crime_type', 'description', 'location', 'date_time_occurred', 'evidence', 'witness_name', 'witness_id', 'witness_phone', 'witness_address']
