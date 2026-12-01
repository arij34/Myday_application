from django.urls import path

from . import views

urlpatterns = [
    path("habits/", views.habits, name="habits"),
    path("habits/new/", views.habit_create, name="habit_create"),
    path("habits/<int:pk>/edit/", views.habit_edit, name="habit_edit"),
    path("habits/<int:pk>/delete/", views.habit_delete, name="habit_delete"),
    path("habits/<int:pk>/complete/", views.habit_complete, name="habit_complete"),
]