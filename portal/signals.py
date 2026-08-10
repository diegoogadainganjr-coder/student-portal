from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from .models import ActivityLog


@receiver(user_logged_in)
def record_login(sender, request, user, **kwargs):
    ActivityLog.objects.create(user=user, action="Signed in", description="Portal login")


@receiver(user_logged_out)
def record_logout(sender, request, user, **kwargs):
    if user:
        ActivityLog.objects.create(user=user, action="Signed out", description="Portal logout")