from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("planner", "0007_prepare_daily_use")]

    operations = [
        migrations.AlterField(
            model_name="task",
            name="repetition",
            field=models.CharField(
                blank=True,
                choices=[("none", "Aucune"), ("daily", "Quotidienne"), ("weekly", "Hebdomadaire")],
                default="none",
                max_length=10,
            ),
        ),
    ]
