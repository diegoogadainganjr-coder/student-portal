from datetime import date
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from portal.models import Assessment, Course, Enrollment, FreeHigherEducationRecord, StudentProfile


class Command(BaseCommand):
    help = "Creates the demo administrator and a sample student portal profile."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(username="admin", defaults={"email": "admin@oopportal.local", "is_staff": True, "is_superuser": True})
        admin.is_staff = admin.is_superuser = True
        admin.set_password("Admin@12345")
        admin.save()
        student, _ = User.objects.get_or_create(username="2026-0001", defaults={"first_name": "Alex", "last_name": "Reyes", "email": "alex@oopportal.local"})
        student.set_password("Student@123")
        student.save()
        profile, _ = StudentProfile.objects.get_or_create(user=student, defaults={"student_id": "2026-0001"})
        items = [
            ("OOP 101", "Object-Oriented Programming", 3, "Mon / Wed · 9:00–10:30 AM", "Prof. Santos"),
            ("DBMS 201", "Database Management Systems", 3, "Tue / Thu · 10:30–12:00 PM", "Prof. Cruz"),
            ("WEB 210", "Web Systems and Technologies", 3, "Mon / Wed · 1:00–2:30 PM", "Prof. Lim"),
        ]
        for code, title, units, schedule, instructor in items:
            course, _ = Course.objects.update_or_create(code=code, defaults={"title": title, "units": units, "instructor": instructor, "schedule": schedule})
            Enrollment.objects.get_or_create(student=profile, course=course, defaults={"schedule": schedule, "grade": "1.75", "status": Enrollment.OFFICIAL})
        Assessment.objects.get_or_create(student=profile, description="Tuition Fee — First Semester", defaults={"amount": "12500.00", "due_date": date(2026, 9, 15)})
        FreeHigherEducationRecord.objects.get_or_create(student=profile, school_year=profile.school_year, semester=profile.semester, defaults={"option_selected": FreeHigherEducationRecord.FREE_EDUCATION})
        self.stdout.write(self.style.SUCCESS("Portal ready. Admin: admin / Admin@12345 | Student: 2026-0001 / Student@123"))
