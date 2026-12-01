from django.db import migrations, models
import django.db.models.deletion


def create_default_habits(apps, schema_editor):
    Habit = apps.get_model("planner", "Habit")
    Habit.objects.bulk_create([Habit(name=name) for name in (
        "Reading", "Drinking water", "No phone time", "Morning routine", "Exercise",
    )], ignore_conflicts=True)


class Migration(migrations.Migration):
    dependencies = [("planner", "0002_seed_default_categories")]
    operations = [
        migrations.AddField(
            model_name="habit", name="custom_days",
            field=models.CharField(blank=True, help_text="Exemple : Mon, Wed, Fri", max_length=30),
        ),
        migrations.CreateModel(
            name="GoalMilestone",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("completed", models.BooleanField(default=False)),
                ("position", models.PositiveIntegerField(default=0)),
                ("goal", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="milestones", to="planner.goal")),
            ],
            options={"ordering": ["position", "id"]},
        ),
        migrations.RunPython(create_default_habits, migrations.RunPython.noop),
    ]
