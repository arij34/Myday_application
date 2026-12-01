from django.db import migrations, models


EXERCISES = [
    ("Tapis", "warmup", "legs", 5, "Échauffement doux pour préparer les jambes."),
    ("Warm up (Lower Body)", "warmup", "legs", 5, "Échauffement ciblé du bas du corps."),
    ("Hip Thrust", "strength", "glutes", None, "Extension de hanches ciblant les fessiers."),
    ("Squat with Smith Machine", "strength", "quads", None, "Squat guidé pour travailler les jambes."),
    ("Leg Extension", "strength", "quads", None, "Extension des genoux ciblant les quadriceps."),
    ("Leg Curl", "strength", "hamstrings", None, "Flexion des genoux ciblant les ischio-jambiers."),
    ("Hip Abduction", "strength", "glutes", None, "Abduction de hanche ciblant les fessiers."),
    ("Hip Adduction", "strength", "legs", None, "Adduction de hanche ciblant l'intérieur des jambes."),
    ("Calf Raise", "strength", "calves", None, "Élévation des mollets."),
    ("Stretching", "stretching", "legs", 5, "Étirements de récupération pour les jambes."),
    ("Vélo – Cardio", "cardio", "legs", 5, "Cardio à intensité adaptée."),
]


def seed_exercises(apps, schema_editor):
    Exercise = apps.get_model("planner", "Exercise")
    for name, exercise_type, muscle_group, duration, description in EXERCISES:
        exercise, _ = Exercise.objects.get_or_create(name=name)
        Exercise.objects.filter(pk=exercise.pk).update(
            exercise_type=exercise_type,
            muscle_group=muscle_group,
            duration_hint_minutes=duration,
            description=description,
        )


class Migration(migrations.Migration):
    dependencies = [("planner", "0013_exercise_library")]

    operations = [
        migrations.AddField(
            model_name="exercise",
            name="duration_hint_minutes",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.RunPython(seed_exercises, migrations.RunPython.noop),
    ]
