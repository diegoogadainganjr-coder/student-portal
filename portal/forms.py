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

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["student_id"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            from .models import StudentProfile
            StudentProfile.objects.create(user=user, student_id=user.username)
        return user

