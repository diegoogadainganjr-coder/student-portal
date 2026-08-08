import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("portal", "0002_freehighereducationrecord")]
    operations = [
        migrations.CreateModel(name="PaymentOrder", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("reference_number", models.CharField(max_length=30, unique=True)), ("amount", models.DecimalField(decimal_places=2, max_digits=10)), ("purpose", models.CharField(max_length=180)), ("status", models.CharField(choices=[("pending", "Pending"), ("paid", "Paid")], default="pending", max_length=10)), ("created_at", models.DateTimeField(auto_now_add=True)), ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="payment_orders", to="portal.studentprofile"))], options={"ordering": ["-created_at"]}),
        migrations.CreateModel(name="StudentSurvey", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("satisfaction", models.PositiveSmallIntegerField()), ("concern", models.CharField(max_length=50)), ("comments", models.TextField(blank=True)), ("updated_at", models.DateTimeField(auto_now=True)), ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="surveys", to="portal.studentprofile"))], options={"ordering": ["-updated_at"]}),
    ]
