from django.urls import path

from . import backup, views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("settings/", views.settings_page, name="settings"),
    path("export/", backup.export_data, name="export"),
    path("import/", backup.import_data, name="import"),
]