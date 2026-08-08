import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("portal", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="FreeHigherEducationRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("school_year", models.CharField(max_length=20)),
                ("semester", models.CharField(max_length=30)),
                ("option_selected", models.CharField(choices=[("free", "Free Education"), ("opt_out", "Opt Out")], max_length=20)),
                ("contribution_amount", models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ("opt_out_reason", models.CharField(blank=True, max_length=220)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="fhe_records", to="portal.studentprofile")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddConstraint(model_name="freehighereducationrecord", constraint=models.UniqueConstraint(fields=("student", "school_year", "semester"), name="one_fhe_choice_per_term")),
    ]
