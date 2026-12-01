import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("planner", "0004_alter_goal_category_alter_habit_frequency")]

    operations = [
        migrations.CreateModel(
            name="PhysicalProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("weight_kg", models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ("height_cm", models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ("target_weight_kg", models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ("weight_updated_at", models.DateField(blank=True, null=True)),
                ("training_days", models.CharField(blank=True, help_text="Exemple : 0,2,4", max_length=30)),
            ],
        ),
        migrations.CreateModel(
            name="WorkoutSession",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session_date", models.DateField()),
                ("session_type", models.CharField(choices=[("strength", "Musculation"), ("cardio", "Cardio"), ("legs", "Jambes"), ("upper", "Haut du corps"), ("abs", "Abdominaux"), ("yoga", "Yoga"), ("other", "Autre")], default="other", max_length=20)),
                ("status", models.CharField(choices=[("planned", "Prévue"), ("completed", "Terminée")], default="planned", max_length=12)),
                ("duration_minutes", models.PositiveIntegerField(default=0)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-session_date", "-created_at"]},
        ),
        migrations.CreateModel(
            name="WeightMeasurement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("weight_kg", models.DecimalField(decimal_places=2, max_digits=5)),
                ("measured_at", models.DateField()),
                ("profile", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="measurements", to="planner.physicalprofile")),
            ],
            options={"ordering": ["measured_at"]},
        ),
        migrations.CreateModel(
            name="WorkoutExercise",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("sets", models.PositiveIntegerField(default=1)),
                ("repetitions", models.PositiveIntegerField(default=1)),
                ("load_kg", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("session", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="exercises", to="planner.workoutsession")),
            ],
            options={"ordering": ["id"]},
        ),
    ]
