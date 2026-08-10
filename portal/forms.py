from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class PortalLoginForm(AuthenticationForm):
    username = forms.CharField(label="Student ID or username", widget=forms.TextInput(attrs={"placeholder": "Student ID or username", "autofocus": True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    email = forms.EmailField()
    student_id = forms.CharField(max_length=30)

    class Meta:
        model = User
        fields = ("student_id", "first_name", "last_name", "email", "password1", "password2")

    def clean_student_id(self):
        value = self.cleaned_data["student_id"].upper().strip()
        if User.objects.filter(username=value).exists():
            raise forms.ValidationError("This Student ID is already registered.")
        return value

    def clean_email(self):
        value = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email__iexact=value).exists():
            raise forms.ValidationError("This email address is already registered.")
        return value


class VerificationCodeForm(forms.Form):
    code = forms.CharField(
        label="Verification code",
        min_length=6,
        max_length=6,
        widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code", "placeholder": "000000"}),
    )

    def clean_code(self):
        value = self.cleaned_data["code"].strip()
        if not value.isdigit() or len(value) != 6:
            raise forms.ValidationError("Enter the 6-digit code from your email.")
        return value

