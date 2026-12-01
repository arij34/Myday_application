import json

from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect

from planner.goals.models import Goal, GoalMilestone
from planner.habits.models import Habit, HabitCompletion
from planner.reviews.models import DailyJournal
from planner.sport.models import (
    Exercise, PhysicalProfile, WeightMeasurement, WorkoutExercise, WorkoutSession,
)
from planner.tasks.models import Task

from .models import Category


def export_data(request):
    data = {}
    for model in (
        Category, Goal, GoalMilestone, Task, Habit, HabitCompletion, DailyJournal,
        Exercise, PhysicalProfile, WeightMeasurement, WorkoutSession, WorkoutExercise,
    ):
        data[model.__name__] = list(model.objects.values())
    response = HttpResponse(json.dumps(data, default=str, ensure_ascii=False, indent=2), content_type="application/json")
    response["Content-Disposition"] = 'attachment; filename="myday-backup.json"'
    return response


def import_data(request):
    if request.method == "POST" and request.FILES.get("backup"):
        try:
            if request.POST.get("confirm_import") != "on":
                raise ValueError("Confirmez l'import avant de continuer.")
            payload = json.load(request.FILES["backup"])
            if not isinstance(payload, dict):
                raise ValueError("La sauvegarde doit être un objet JSON.")
            supported_models = (
                "Category", "Goal", "GoalMilestone", "Task", "Habit", "HabitCompletion",
                "DailyJournal", "Exercise", "PhysicalProfile", "WeightMeasurement", "WorkoutSession", "WorkoutExercise",
            )
            if any(key not in supported_models or not isinstance(value, list) for key, value in payload.items()):
                raise ValueError("La sauvegarde contient une structure inconnue.")
            for model_name in supported_models:
                for item in payload.get(model_name, []):
                    if not isinstance(item, dict):
                        raise ValueError(f"Entrée invalide dans {model_name}.")
            with transaction.atomic():
                if request.POST.get("mode") == "replace":
                    DailyJournal.objects.all().delete()
                    HabitCompletion.objects.all().delete()
                    GoalMilestone.objects.all().delete()
                    Task.objects.all().delete()
                    Habit.objects.all().delete()
                    Goal.objects.all().delete()
                    Category.objects.all().delete()
                categories = {}
                for item in payload.get("Category", []):
                    category, _ = Category.objects.update_or_create(
                        name=item["name"], defaults={"color": item.get("color", "#8065B5")}
                    )
                    categories[item.get("id")] = category
                goals = {}
                for item in payload.get("Goal", []):
                    values = {key: item.get(key) for key in ("description", "category", "target_date", "status", "progress")}
                    goal, _ = Goal.objects.update_or_create(title=item["title"], defaults=values)
                    goals[item.get("id")] = goal
                habits = {}
                for item in payload.get("Habit", []):
                    values = {key: item.get(key) for key in ("description", "frequency", "active")}
                    habit, _ = Habit.objects.update_or_create(name=item["name"], defaults=values)
                    habits[item.get("id")] = habit
                for item in payload.get("Task", []):
                    values = {key: item.get(key) for key in ("description", "priority", "status", "planned_date", "due_date")}
                    values["category"] = categories.get(item.get("category_id"))
                    values["goal"] = goals.get(item.get("goal_id"))
                    Task.objects.update_or_create(title=item["title"], defaults=values)
                for item in payload.get("GoalMilestone", []):
                    goal = goals.get(item.get("goal_id"))
                    if goal:
                        GoalMilestone.objects.update_or_create(
                            goal=goal, title=item["title"],
                            defaults={"completed": item.get("completed", False), "position": item.get("position", 0)},
                        )
                for item in payload.get("HabitCompletion", []):
                    habit = habits.get(item.get("habit_id"))
                    if habit:
                        HabitCompletion.objects.get_or_create(habit=habit, date=item["date"])
                for item in payload.get("DailyJournal", []):
                    values = {key: item.get(key, "") for key in ("mood", "activities", "achievements", "gratitude", "difficulties", "tomorrow")}
                    DailyJournal.objects.update_or_create(date=item["date"], defaults=values)
                library_exercises = {}
                for item in payload.get("Exercise", []):
                    exercise, _ = Exercise.objects.update_or_create(
                        name=item["name"],
                        defaults={
                            "exercise_type": item.get("exercise_type", "strength"),
                            "muscle_group": item.get("muscle_group", ""),
                            "duration_hint_minutes": item.get("duration_hint_minutes"),
                            "description": item.get("description", ""),
                            "personal_notes": item.get("personal_notes", ""),
                        },
                    )
                    library_exercises[item.get("id")] = exercise
                imported_profile = None
                for item in payload.get("PhysicalProfile", []):
                    imported_profile = PhysicalProfile.objects.update_or_create(pk=1, defaults={
                        key: item.get(key) for key in ("weight_kg", "height_cm", "target_weight_kg", "weight_updated_at", "training_days")
                    })[0]
                profiles = {item.get("id"): imported_profile for item in payload.get("PhysicalProfile", [])}
                for item in payload.get("WeightMeasurement", []):
                    profile = profiles.get(item.get("profile_id"), imported_profile)
                    if profile:
                        WeightMeasurement.objects.update_or_create(
                            profile=profile, measured_at=item["measured_at"],
                            defaults={"weight_kg": item["weight_kg"]},
                        )
                sessions = {}
                for item in payload.get("WorkoutSession", []):
                    session, _ = WorkoutSession.objects.update_or_create(
                        session_date=item["session_date"], session_type=item.get("session_type", "other"),
                        defaults={
                            "title": item.get("title", ""),
                            "status": item.get("status", "planned"),
                            "duration_minutes": item.get("duration_minutes", 0),
                            "notes": item.get("notes", ""),
                        },
                    )
                    sessions[item.get("id")] = session
                for item in payload.get("WorkoutExercise", []):
                    session = sessions.get(item.get("session_id"))
                    if session:
                        WorkoutExercise.objects.update_or_create(
                            session=session, name=item["name"],
                            defaults={
                                "library_exercise": library_exercises.get(item.get("library_exercise_id")),
                                "exercise_type": item.get("exercise_type", "strength"),
                                "sets": item.get("sets"), "repetitions": item.get("repetitions"),
                                "duration_minutes": item.get("duration_minutes"),
                                "load_kg": item.get("load_kg"), "notes": item.get("notes", ""),
                                "position": item.get("position", 0),
                            },
                        )
            messages.success(request, "Sauvegarde importée.")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            messages.error(request, f"Fichier invalide : {exc}")
    return redirect("planner:settings")