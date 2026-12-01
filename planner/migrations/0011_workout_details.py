from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("planner", "0010_add_prayer_notebook_habit")]

    operations = [
        migrations.AlterModelOptions(
            name="workoutexercise", options={"ordering": ["position", "id"]},
        ),
        migrations.AddField(
            model_name="workoutsession", name="title",
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.AlterField(
            model_name="workoutsession", name="status",
            field=models.CharField(
                choices=[("planned", "Prévue"), ("completed", "Terminée"), ("cancelled", "Annulée")],
                default="planned", max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="workoutexercise", name="exercise_type",
            field=models.CharField(
                choices=[("warmup", "Échauffement"), ("strength", "Musculation"), ("cardio", "Cardio"), ("stretching", "Étirement")],
                default="strength", max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="workoutexercise", name="duration_minutes",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="workoutexercise", name="notes",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="workoutexercise", name="position",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AlterField(
            model_name="workoutexercise", name="sets",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name="workoutexercise", name="repetitions",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
