from django.contrib import admin
from .models import Assessment, Course, Enrollment, FreeHigherEducationRecord, PaymentOrder, StudentProfile, StudentSurvey, TeacherProfile

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("student_id", "user", "program", "year_level")
    search_fields = ("student_id", "user__username", "user__first_name", "user__last_name")

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "units", "instructor", "teacher")
    search_fields = ("code", "title")

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "schedule", "status")
    list_filter = ("status",)
    actions = ("mark_official",)

    @admin.action(description="Mark selected enrollments as Official")
    def mark_official(self, request, queryset):
        queryset.update(status=Enrollment.OFFICIAL)
admin.site.register(Assessment)
admin.site.register(FreeHigherEducationRecord)
admin.site.register(PaymentOrder)
admin.site.register(StudentSurvey)
admin.site.register(TeacherProfile)
admin.site.site_header = "OOP Final Project Administration"
admin.site.site_title = "OOP Portal Admin"
