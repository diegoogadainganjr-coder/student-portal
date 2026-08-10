from django.contrib.auth.models import User
from django.db import models


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    student_id = models.CharField(max_length=30, unique=True)
    program = models.CharField(max_length=120, default="BS Information Technology")
    year_level = models.CharField(max_length=30, default="3rd Year")
    school_year = models.CharField(max_length=20, default="2026–2027")
    semester = models.CharField(max_length=30, default="1st Semester")

    def __str__(self):
        return f"{self.student_id} — {self.user.get_full_name() or self.user.username}"


class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="teacher_profile")
    employee_id = models.CharField(max_length=30, unique=True)
    department = models.CharField(max_length=100, default="College of Computing")

    def __str__(self):
        return f"{self.employee_id} — {self.user.get_full_name() or self.user.username}"


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=160)
    units = models.PositiveSmallIntegerField(default=3)
    instructor = models.CharField(max_length=100, blank=True)
    teacher = models.ForeignKey(TeacherProfile, null=True, blank=True, on_delete=models.SET_NULL, related_name="courses")
    schedule = models.CharField(max_length=120, blank=True, help_text="Example: Mon / Wed · 9:00–10:30 AM")

    def __str__(self):
        return f"{self.code} — {self.title}"


class Enrollment(models.Model):
    PROCESSING = "processing"
    OFFICIAL = "official"
    STATUS_CHOICES = [(PROCESSING, "Processing"), (OFFICIAL, "Official")]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    schedule = models.CharField(max_length=120, blank=True)
    grade = models.CharField(max_length=10, blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=OFFICIAL)

    class Meta:
        unique_together = ("student", "course")


class Assessment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="assessments")
    description = models.CharField(max_length=180)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField(null=True, blank=True)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return self.description


class FreeHigherEducationRecord(models.Model):
    FREE_EDUCATION = "free"
    OPT_OUT = "opt_out"
    OPTIONS = [(FREE_EDUCATION, "Free Education"), (OPT_OUT, "Opt Out")]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="fhe_records")
    school_year = models.CharField(max_length=20)
    semester = models.CharField(max_length=30)
    option_selected = models.CharField(max_length=20, choices=OPTIONS)
    contribution_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    opt_out_reason = models.CharField(max_length=220, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["student", "school_year", "semester"], name="one_fhe_choice_per_term")]

    def __str__(self):
        return f"{self.student} — {self.get_option_selected_display()} ({self.school_year}, {self.semester})"


class PaymentOrder(models.Model):
    PENDING = "pending"
    PAID = "paid"
    STATUS_CHOICES = [(PENDING, "Pending"), (PAID, "Paid")]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="payment_orders")
    reference_number = models.CharField(max_length=30, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    purpose = models.CharField(max_length=180)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class StudentSurvey(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="surveys")
    satisfaction = models.PositiveSmallIntegerField()
    concern = models.CharField(max_length=50)
    comments = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]


class ActivityLog(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="activity_logs")
    action = models.CharField(max_length=80)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Activity log"
        verbose_name_plural = "Activity logs"

    def __str__(self):
        return f"{self.action} — {self.user or 'Anonymous'}"