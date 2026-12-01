from django.db import migrations


def create_default_categories(apps, schema_editor):
    Category = apps.get_model("planner", "Category")
    Category.objects.bulk_create(
        [Category(name=name) for name in ("University", "Personal", "Housework", "Health & Sport")],
        ignore_conflicts=True,
    )


class Migration(migrations.Migration):
    dependencies = [("planner", "0001_initial")]

    operations = [migrations.RunPython(create_default_categories, migrations.RunPython.noop)]
