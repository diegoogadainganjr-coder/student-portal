# Generated manually for the OOP Final Project portal.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Course", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("code", models.CharField(max_length=20, unique=True)), ("title", models.CharField(max_length=160)), ("units", models.PositiveSmallIntegerField(default=3)), ("instructor", models.CharField(blank=True, max_length=100))]),
        migrations.CreateModel(name="StudentProfile", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("student_id", models.CharField(max_length=30, unique=True)), ("program", models.CharField(default="BS Information Technology", max_length=120)), ("year_level", models.CharField(default="3rd Year", max_length=30)), ("school_year", models.CharField(default="2026–2027", max_length=20)), ("semester", models.CharField(default="1st Semester", max_length=30)), ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="student_profile", to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="Enrollment", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("schedule", models.CharField(blank=True, max_length=120)), ("grade", models.CharField(blank=True, max_length=10)), ("course", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="portal.course")), ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="enrollments", to="portal.studentprofile"))], options={"unique_together": {("student", "course")}}),
        migrations.CreateModel(name="Assessment", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("description", models.CharField(max_length=180)), ("amount", models.DecimalField(decimal_places=2, max_digits=10)), ("due_date", models.DateField(blank=True, null=True)), ("paid", models.BooleanField(default=False)), ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assessments", to="portal.studentprofile"))]),
    ]

