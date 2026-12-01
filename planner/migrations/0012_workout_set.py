import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("planner", "0011_workout_details")]

    operations = [
        migrations.CreateModel(
            name="WorkoutSet",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("set_number", models.PositiveIntegerField()),
                ("repetitions", models.PositiveIntegerField(blank=True, null=True)),
                ("load_kg", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                (
                    "exercise",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="sets_detail",
                        to="planner.workoutexercise",
                    ),
                ),
            ],
            options={"ordering": ["set_number", "id"]},
        ),
        migrations.AddConstraint(
            model_name="workoutset",
            constraint=models.UniqueConstraint(
                fields=("exercise", "set_number"),
                name="unique_workout_set_number",
            ),
        ),
    ]
