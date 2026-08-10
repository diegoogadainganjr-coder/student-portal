from decimal import Decimal
from datetime import datetime
import re
import secrets
import time
from django.core.mail import send_mail
from django.db import IntegrityError
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PortalLoginForm, RegistrationForm, VerificationCodeForm
from .models import Course, Enrollment, FreeHigherEducationRecord, PaymentOrder, StudentSurvey


def schedules_conflict(first, second):
    """Return True only when two day/time schedules overlap."""
    if not first or not second or "announced" in first.lower() or "announced" in second.lower():
        return False
    day_pattern = r"Mon|Tue|Wed|Thu|Fri|Sat|Sun"
    first_days, second_days = set(re.findall(day_pattern, first)), set(re.findall(day_pattern, second))
    time_pattern = r"(\d{1,2}:\d{2})\s*[–-]\s*(\d{1,2}:\d{2})\s*(AM|PM)"
    first_match, second_match = re.search(time_pattern, first, re.I), re.search(time_pattern, second, re.I)
    if not first_days.intersection(second_days) or not first_match or not second_match:
        return False
    def bounds(match):
        start, end, meridiem = match.groups()
        return (datetime.strptime(f"{start} {meridiem.upper()}", "%I:%M %p").time(), datetime.strptime(f"{end} {meridiem.upper()}", "%I:%M %p").time())
    first_start, first_end = bounds(first_match)
    second_start, second_end = bounds(second_match)
    return first_start < second_end and second_start < first_end


class PortalLoginView(LoginView):
    template_name = "portal/login.html"
    authentication_form = PortalLoginForm
    redirect_authenticated_user = True


def _send_verification_code(request, pending):
    code = f"{secrets.randbelow(900000) + 100000}"
    pending.update({"code": code, "expires_at": int(time.time()) + 15 * 60, "attempts": 0})
    request.session["pending_registration"] = pending
    request.session.modified = True
    send_mail(
        "Verify your OOP Portal email",
        f"Your verification code is: {code}\n\nThis code expires in 15 minutes. If you did not start this registration, you can ignore this email.",
        None,
        [pending["email"]],
        fail_silently=False,
    )


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            pending = {
                "student_id": form.cleaned_data["student_id"],
                "first_name": form.cleaned_data["first_name"],
                "last_name": form.cleaned_data["last_name"],
                "email": form.cleaned_data["email"],
                "password": form.cleaned_data["password1"],
            }
            try:
                _send_verification_code(request, pending)
            except Exception:
                messages.error(request, "We could not send the verification email. Please check the email setup and try again.")
            else:
                messages.info(request, "We sent a 6-digit verification code to your email address.")
                return redirect("verify_email")
    else:
        form = RegistrationForm()
    return render(request, "portal/register.html", {"form": form})


def verify_email(request):
    pending = request.session.get("pending_registration")
    if not pending:
        messages.info(request, "Start by creating your account.")
        return redirect("register")
    if request.method == "POST":
        form = VerificationCodeForm(request.POST)
        if form.is_valid():
            if int(time.time()) > pending.get("expires_at", 0):
                messages.error(request, "That code has expired. Request a new one below.")
            elif pending.get("attempts", 0) >= 5:
                request.session.pop("pending_registration", None)
                messages.error(request, "Too many attempts. Please register again.")
                return redirect("register")
            elif not secrets.compare_digest(form.cleaned_data["code"], pending.get("code", "")):
                pending["attempts"] = pending.get("attempts", 0) + 1
                request.session["pending_registration"] = pending
                messages.error(request, "That verification code is incorrect.")
            else:
                from django.contrib.auth.models import User
                from .models import StudentProfile
                try:
                    user = User.objects.create_user(
                        username=pending["student_id"], email=pending["email"], password=pending["password"],
                        first_name=pending["first_name"], last_name=pending["last_name"],
                    )
                    StudentProfile.objects.create(user=user, student_id=user.username)
                except IntegrityError:
                    messages.error(request, "That student ID or email is already registered. Please create your account again.")
                    request.session.pop("pending_registration", None)
                    return redirect("register")
                request.session.pop("pending_registration", None)
                login(request, user)
                messages.success(request, "Your email has been verified and your account is ready.")
                return redirect("dashboard")
    else:
        form = VerificationCodeForm()
    return render(request, "portal/verify_email.html", {"form": form, "email": pending["email"]})


def resend_verification(request):
    if request.method != "POST":
        return redirect("verify_email")
    pending = request.session.get("pending_registration")
    if not pending:
        return redirect("register")
    try:
        _send_verification_code(request, pending)
    except Exception:
        messages.error(request, "We could not send another email. Please try again later.")
    else:
        messages.success(request, "A new verification code has been sent.")
    return redirect("verify_email")


@login_required
def dashboard(request):
    if hasattr(request.user, "teacher_profile"):
        return redirect("teacher_grades")
    profile = getattr(request.user, "student_profile", None)
    enrollments = profile.enrollments.select_related("course") if profile else []
    assessments = profile.assessments.all() if profile else []
    total_units = sum(item.course.units for item in enrollments)
    outstanding = sum((item.amount for item in assessments if not item.paid), Decimal("0.00"))
    graded_enrollments = []
    for item in enrollments:
        try:
            graded_enrollments.append((Decimal(item.grade.strip()), item.course.units))
        except (AttributeError, ValueError, ArithmeticError):
            continue
    gpa = None
    if graded_enrollments:
        weighted_total = sum(grade * units for grade, units in graded_enrollments)
        graded_units = sum(units for _, units in graded_enrollments)
        gpa = weighted_total / graded_units
    context = {
        "profile": profile,
        "enrollments": enrollments,
        "assessment_count": len(assessments),
        "total_units": total_units,
        "outstanding": outstanding,
        "gpa": gpa,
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
    assessment_list = profile.assessments.all() if profile else []
    total_assessed = sum((item.amount for item in assessment_list), Decimal("0.00"))
    total_balance = sum((item.amount for item in assessment_list if not item.paid), Decimal("0.00"))
    return render(request, "portal/assessments.html", {"profile": profile, "assessments": assessment_list, "total_assessed": total_assessed, "total_balance": total_balance})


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
    if not profile:
        messages.error(request, "Pre-registration is available for student accounts only.")
        return redirect("dashboard")
    enrolled = profile.enrollments.exists()
    available_courses = Course.objects.exclude(enrollment__student=profile).distinct()
    if request.method == "POST" and not enrolled:
        selected_ids = request.POST.getlist("courses")
        selected_courses = available_courses.filter(id__in=selected_ids)
        if not selected_courses.exists():
            messages.error(request, "Select at least one subject to continue.")
        else:
            conflicting_pairs = []
            selected_list = list(selected_courses)
            for index, course in enumerate(selected_list):
                for other in selected_list[index + 1:]:
                    if schedules_conflict(course.schedule, other.schedule):
                        conflicting_pairs.append(f"{course.code} and {other.code}")
            if conflicting_pairs:
                messages.error(request, "Schedule conflict detected: " + ", ".join(conflicting_pairs) + ". Choose subjects with different meeting times.")
                return render(request, "portal/preregistration.html", {"profile": profile, "enrolled": False, "available_courses": available_courses})
            for course in selected_courses:
                Enrollment.objects.get_or_create(student=profile, course=course, defaults={"schedule": course.schedule or "Schedule to be announced", "status": Enrollment.PROCESSING})
            messages.success(request, f"Pre-registration submitted: {selected_courses.count()} subject(s) are now Processing. Your adviser will mark them Official after review.")
            return redirect("courses")
    return render(request, "portal/preregistration.html", {"profile": profile, "enrolled": enrolled, "available_courses": available_courses})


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


@login_required
def teacher_grades(request):
    teacher = getattr(request.user, "teacher_profile", None)
    if not teacher:
        messages.error(request, "This page is available to teacher accounts only.")
        return redirect("dashboard")
    enrollments = Enrollment.objects.filter(course__teacher=teacher).select_related("student__user", "course")
    if request.method == "POST":
        enrollment = get_object_or_404(enrollments, pk=request.POST.get("enrollment_id"))
        grade_value = request.POST.get("grade", "").strip()
        if grade_value.upper() == "INC":
            enrollment.grade = "INC"
            enrollment.save(update_fields=["grade"])
            messages.success(request, f"Grade for {enrollment.student.user.get_full_name() or enrollment.student.student_id} has been saved.")
        else:
            try:
                numeric_grade = Decimal(grade_value)
                if not Decimal("1.00") <= numeric_grade <= Decimal("5.00"):
                    raise ValueError
            except (ArithmeticError, ValueError):
                messages.error(request, "Enter a numeric grade from 1.00 to 5.00, or INC.")
            else:
                enrollment.grade = f"{numeric_grade:.2f}"
                enrollment.save(update_fields=["grade"])
                messages.success(request, f"Grade for {enrollment.student.user.get_full_name() or enrollment.student.student_id} has been saved.")
        return redirect("teacher_grades")
    try:
        edit_id = int(request.GET.get("edit", ""))
    except ValueError:
        edit_id = None
    return render(request, "portal/teacher_grades.html", {"teacher": teacher, "enrollments": enrollments, "edit_id": edit_id})
