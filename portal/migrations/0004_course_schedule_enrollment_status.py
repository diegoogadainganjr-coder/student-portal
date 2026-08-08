from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("portal", "0003_paymentorder_studentsurvey")]
    operations = [
        migrations.AddField(model_name="course", name="schedule", field=models.CharField(blank=True, help_text="Example: Mon / Wed · 9:00–10:30 AM", max_length=120)),
        migrations.AddField(model_name="enrollment", name="status", field=models.CharField(choices=[("processing", "Processing"), ("official", "Official")], default="official", max_length=15)),
    ]
