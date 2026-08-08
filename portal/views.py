from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PortalLoginForm, RegistrationForm
from .models import FreeHigherEducationRecord, PaymentOrder, StudentSurvey


class PortalLoginView(LoginView):
    template_name = "portal/login.html"
    authentication_form = PortalLoginForm
    redirect_authenticated_user = True


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your student account is ready.")
            return redirect("dashboard")
    else:
        form = RegistrationForm()
    return render(request, "portal/register.html", {"form": form})


@login_required
def dashboard(request):
    profile = getattr(request.user, "student_profile", None)
    enrollments = profile.enrollments.select_related("course") if profile else []
    assessments = profile.assessments.all() if profile else []
    total_units = sum(item.course.units for item in enrollments)
    outstanding = sum((item.amount for item in assessments if not item.paid), Decimal("0.00"))
    context = {
        "profile": profile,
        "enrollments": enrollments,
        "assessment_count": len(assessments),
        "total_units": total_units,
        "outstanding": outstanding,
        "gpa": "1.75" if enrollments else "—",
    }
    return render(request, "portal/dashboard.html", context)


@login_required
def courses(request):
    profile = getattr(request.user, "student_profile", None)
    return render(request, "portal/courses.html", {"profile": profile, "enrollments": profile.enrollments.select_related("course") if profile else []})


@login_required
def records(request):
    profile = getattr(request.user, "student_profile", None)
    return render(request, "portal/records.html", {"profile": profile, "enrollments": profile.enrollments.select_related("course") if profile else []})


@login_required
def assessments(request):
    profile = getattr(request.user, "student_profile", None)
    return render(request, "portal/assessments.html", {"profile": profile, "assessments": profile.assessments.all() if profile else []})


@login_required
def profile(request):
    if request.method == "POST":
        request.user.first_name = request.POST.get("first_name", "").strip()
        request.user.last_name = request.POST.get("last_name", "").strip()
        request.user.email = request.POST.get("email", "").strip()
        request.user.save()
        messages.success(request, "Your account details have been updated.")
        return redirect("profile")
    return render(request, "portal/profile.html", {"profile": getattr(request.user, "student_profile", None)})


@login_required
def preregistration(request):
    profile = getattr(request.user, "student_profile", None)
    enrolled = profile and profile.enrollments.exists()
    return render(request, "portal/preregistration.html", {"profile": profile, "enrolled": enrolled})


@login_required
def free_education(request):
    profile = getattr(request.user, "student_profile", None)
    if not profile:
        messages.error(request, "Free Higher Education records are available for student accounts only.")
        return redirect("dashboard")
    if request.method == "POST":
        choice = request.POST.get("option_selected")
        reason = request.POST.get("opt_out_reason", "").strip()
        if choice not in {FreeHigherEducationRecord.FREE_EDUCATION, FreeHigherEducationRecord.OPT_OUT}:
            messages.error(request, "Please choose a valid FHE option.")
        elif choice == FreeHigherEducationRecord.OPT_OUT and not reason:
            messages.error(request, "Please provide your reason for opting out.")
        else:
            record, created = FreeHigherEducationRecord.objects.update_or_create(
                student=profile, school_year=profile.school_year, semester=profile.semester,
                defaults={"option_selected": choice, "opt_out_reason": reason if choice == FreeHigherEducationRecord.OPT_OUT else "", "contribution_amount": None},
            )
            messages.success(request, "Your FHE option has been submitted." if created else "Your FHE option has been updated.")
            return redirect("free_education")
    return render(request, "portal/free_education.html", {"profile": profile, "records": profile.fhe_records.all()})


@login_required
def fhe_form(request, record_id):
    profile = getattr(request.user, "student_profile", None)
    record = get_object_or_404(FreeHigherEducationRecord, pk=record_id, student=profile)
    return render(request, "portal/fhe_form.html", {"profile": profile, "record": record})


@login_required
def payment_order(request):
    profile = getattr(request.user, "student_profile", None)
    if not profile:
        messages.error(request, "Payment orders are available for student accounts only.")
        return redirect("dashboard")
    outstanding = sum((assessment.amount for assessment in profile.assessments.filter(paid=False)), Decimal("0.00"))
    if request.method == "POST":
        if not outstanding:
            messages.info(request, "You have no outstanding assessment to include in a payment order.")
        else:
            reference = f"PO-{profile.student_id}-{PaymentOrder.objects.filter(student=profile).count() + 1:03d}"
            order = PaymentOrder.objects.create(student=profile, reference_number=reference, amount=outstanding, purpose=f"Outstanding assessment — {profile.school_year} {profile.semester}")
            messages.success(request, f"Payment order {order.reference_number} has been created.")
        return redirect("payment_order")
    return render(request, "portal/payment_order.html", {"profile": profile, "outstanding": outstanding, "orders": profile.payment_orders.all()})


@login_required
def update_survey(request):
    profile = getattr(request.user, "student_profile", None)
    if not profile:
        messages.error(request, "Surveys are available for student accounts only.")
        return redirect("dashboard")
    survey = profile.surveys.first()
    if request.method == "POST":
        satisfaction = request.POST.get("satisfaction")
        concern = request.POST.get("concern", "").strip()
        comments = request.POST.get("comments", "").strip()
        if satisfaction not in {"1", "2", "3", "4", "5"} or not concern:
            messages.error(request, "Please select a satisfaction rating and your main concern.")
        else:
            survey, created = StudentSurvey.objects.update_or_create(student=profile, defaults={"satisfaction": int(satisfaction), "concern": concern, "comments": comments})
            messages.success(request, "Your survey has been submitted." if created else "Your survey response has been updated.")
            return redirect("update_survey")
    return render(request, "portal/update_survey.html", {"profile": profile, "survey": survey})
