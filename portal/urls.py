from django.contrib.auth.views import LogoutView, PasswordChangeDoneView, PasswordChangeView
from django.urls import path
from . import views

urlpatterns = [
    path("", views.PortalLoginView.as_view(), name="login"),
    path("register/", views.register, name="register"),
    path("verify-email/", views.verify_email, name="verify_email"),
    path("verify-email/resend/", views.resend_verification, name="resend_verification"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("courses/", views.courses, name="courses"),
    path("records/", views.records, name="records"),
    path("assessments/", views.assessments, name="assessments"),
    path("profile/", views.profile, name="profile"),
    path("pre-registration/", views.preregistration, name="preregistration"),
    path("free-education/", views.free_education, name="free_education"),
    path("free-education/form/<int:record_id>/", views.fhe_form, name="fhe_form"),
    path("payment-order/", views.payment_order, name="payment_order"),
    path("update-survey/", views.update_survey, name="update_survey"),
    path("teacher/grades/", views.teacher_grades, name="teacher_grades"),
    path("change-password/", PasswordChangeView.as_view(template_name="portal/change_password.html", success_url="/change-password/done/"), name="password_change"),
    path("change-password/done/", PasswordChangeDoneView.as_view(template_name="portal/password_change_done.html"), name="password_change_done"),
]
