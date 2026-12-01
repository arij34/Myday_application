from django.db import migrations, models


CATEGORIES = ("Études", "Sport", "Santé", "Personnel", "Maison")

HABITS = (
    ("Marcher pendant 1 heure", "Marcher une fois par semaine.", "weekly"),
    ("Boire suffisamment d'eau", "Boire suffisamment d'eau chaque jour.", "daily"),
    ("Ranger mon lit chaque matin", "Ranger mon lit au réveil.", "daily"),
    ("Garder mon armoire rangée", "Vérifier que mon armoire reste bien rangée chaque jour.", "daily"),
    ("Lire 10 pages chaque soir", "Lire 10 pages avant de dormir.", "daily"),
    ("Préparer la liste du lendemain", "Préparer ma liste de tâches chaque nuit.", "daily"),
    ("Une heure sans téléphone", "Passer une heure par jour sans téléphone.", "daily"),
    ("Me réveiller à 7 h 30", "Objectif idéal : 7 h 30. Heure limite : 8 h 00.", "daily"),
)


def prepare_defaults(apps, schema_editor):
    Category = apps.get_model("planner", "Category")
    Habit = apps.get_model("planner", "Habit")

    for name in CATEGORIES:
        Category.objects.get_or_create(name=name, defaults={"color": "#D9B8A7"})

    existing_names = set(Habit.objects.values_list("name", flat=True))
    for name, description, frequency in HABITS:
        aliases = {
            "Marcher pendant 1 heure": "🌿 Sport",
            "Boire suffisamment d'eau": "💧 Santé",
            "Ranger mon lit chaque matin": "Ranger mon lit 🛏",
            "Garder mon armoire rangée": "Garder mon armoire rangée 👚",
            "Lire 10 pages chaque soir": "Lire 📚",
            "Préparer la liste du lendemain": "Organiser ma journée",
            "Une heure sans téléphone": "📵 Temps sans téléphone",
            "Me réveiller à 7 h 30": "🌞 Réveil tôt",
        }
        if name in existing_names or aliases[name] in existing_names:
            continue
        Habit.objects.create(name=name, description=description, frequency=frequency, active=True)


class Migration(migrations.Migration):
    dependencies = [("planner", "0006_alter_goal_category_alter_habit_frequency")]

    operations = [
        migrations.AddField(
            model_name="task",
            name="repetition",
            field=models.CharField(
                choices=[("none", "Aucune"), ("daily", "Quotidienne"), ("weekly", "Hebdomadaire")],
                default="none",
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name="task",
            name="notes",
            field=models.TextField(blank=True),
        ),
        migrations.RunPython(prepare_defaults, migrations.RunPython.noop),
    ]
