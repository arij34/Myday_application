import django.db.models.deletion
from django.db import migrations, models


def migrate_existing_exercises(apps, schema_editor):
    Exercise = apps.get_model("planner", "Exercise")
    WorkoutExercise = apps.get_model("planner", "WorkoutExercise")
    for row in WorkoutExercise.objects.values("name", "exercise_type").distinct():
        exercise, _ = Exercise.objects.get_or_create(
            name=row["name"],
            defaults={
                "exercise_type": row["exercise_type"],
                "muscle_group": "other",
            },
        )
        WorkoutExercise.objects.filter(
            name=row["name"], exercise_type=row["exercise_type"],
        ).update(library_exercise=exercise)


class Migration(migrations.Migration):
    dependencies = [("planner", "0012_workout_set")]

    operations = [
        migrations.CreateModel(
            name="Exercise",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, unique=True)),
                ("exercise_type", models.CharField(choices=[("strength", "Musculation"), ("warmup", "Échauffement"), ("cardio", "Cardio"), ("stretching", "Étirement")], default="strength", max_length=12)),
                ("muscle_group", models.CharField(choices=[("glutes", "Fessiers"), ("quads", "Quadriceps"), ("hamstrings", "Ischio-jambiers"), ("calves", "Mollets"), ("legs", "Jambes"), ("back", "Dos"), ("chest", "Pectoraux"), ("shoulders", "Épaules"), ("arms", "Bras"), ("abs", "Abdominaux"), ("full_body", "Corps entier"), ("other", "Autre")], default="other", max_length=14)),
                ("description", models.TextField(blank=True)),
                ("personal_notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.AddField(
            model_name="workoutexercise",
            name="library_exercise",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="workout_entries", to="planner.exercise"),
        ),
        migrations.RunPython(migrate_existing_exercises, migrations.RunPython.noop),
    ]
