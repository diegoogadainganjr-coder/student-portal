from django.contrib import admin
from .models import ActivityLog, Assessment, Course, Enrollment, FreeHigherEducationRecord, PaymentOrder, StudentProfile, StudentSurvey, TeacherProfile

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

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "action", "description")
    list_filter = ("action", "created_at")
    search_fields = ("user__username", "user__first_name", "user__last_name", "description")
    readonly_fields = ("created_at", "user", "action", "description")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False