from django.urls import path

from . import views

urlpatterns = [
    path("sport/", views.sport, name="sport"),
    path("sport/exercises/", views.exercise_library, name="exercise_library"),
    path("sport/exercises/new/", views.exercise_create, name="exercise_create"),
    path("sport/exercises/<int:pk>/edit/", views.exercise_edit, name="exercise_edit"),
    path("sport/exercise-library/<int:pk>/delete/", views.exercise_library_delete, name="exercise_library_delete"),
    path("sport/profile/", views.sport_profile, name="sport_profile"),
    path("sport/weights/add/", views.weight_add, name="weight_add"),
    path("sport/sessions/new/", views.session_create, name="session_create"),
    path("sport/sessions/<int:pk>/edit/", views.session_edit, name="session_edit"),
    path("sport/sessions/<int:pk>/delete/", views.session_delete, name="session_delete"),
    path("sport/sessions/<int:pk>/exercises/add/", views.exercise_add, name="exercise_add"),
    path("sport/exercises/<int:pk>/delete/", views.exercise_delete, name="exercise_delete"),
    path("sport/sessions/<int:pk>/", views.session_detail, name="session_detail"),
    path("sport/progress/", views.exercise_progress, name="exercise_progress"),
    path("sport/sessions/<int:pk>/complete/", views.session_complete, name="session_complete"),
    path("sport/weight/<int:pk>/edit/", views.weight_edit, name="weight_edit"),
    path("sport/weight/<int:pk>/delete/", views.weight_delete, name="weight_delete"),
    path("sport/sessions/<int:pk>/duplicate/", views.session_duplicate, name="session_duplicate"),
    path("sport/sessions/<int:pk>/reorder/", views.session_reorder, name="session_reorder"),
]