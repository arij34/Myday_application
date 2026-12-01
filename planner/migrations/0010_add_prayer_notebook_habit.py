from django.db import migrations


HABIT_NAME = "📖 Compléter mon cahier de prière"


def add_prayer_notebook_habit(apps, schema_editor):
    Habit = apps.get_model("planner", "Habit")
    Habit.objects.get_or_create(
        name=HABIT_NAME,
        defaults={
            "description": "Compléter mon cahier de prière chaque vendredi.",
            "frequency": "weekly",
            "custom_days": "vendredi",
            "active": True,
        },
    )


class Migration(migrations.Migration):
    dependencies = [("planner", "0009_alter_task_priority")]

    operations = [
        migrations.RunPython(add_prayer_notebook_habit, migrations.RunPython.noop),
    ]
