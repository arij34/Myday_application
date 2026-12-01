from django.urls import path

from . import views

urlpatterns = [
    path("week/", views.week, name="week"),
    path("calendar/", views.calendar_view, name="calendar"),
    path("calendar/tasks/add/", views.calendar_add_task, name="calendar_add_task"),
    path("week/<int:pk>/move/", views.week_move_task, name="week_move_task"),
    path("week/<str:day>/add/", views.week_add_task, name="week_add_task"),
]