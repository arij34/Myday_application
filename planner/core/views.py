import calendar as calendar_module
from datetime import date, timedelta

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render

from planner.goals.models import Goal
from planner.habits.models import Habit
from planner.sport.models import WorkoutSession
from planner.sport.services import physical_profile, weight_reminder
from planner.tasks.models import Task

from .forms import CategoryForm
from .models import Category


def error_404(request, exception):
    return render(request, "404.html", status=404)


def error_500(request):
    return render(request, "500.html", status=500)


def _dashboard_calendar(request, today):
    """Prépare les données du mini-calendrier affiché sur le tableau de bord."""
    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
        if month not in range(1, 13):
            raise ValueError
        date(year, month, 1)
        selected_day = date.fromisoformat(request.GET.get("day", today.isoformat()))
    except (TypeError, ValueError):
        messages.error(request, "La date du calendrier est invalide.")
        year, month, selected_day = today.year, today.month, today

    month_weeks = calendar_module.Calendar(firstweekday=0).monthdatescalendar(year, month)
    month_tasks = {}
    for task in Task.objects.filter(
        planned_date__range=(month_weeks[0][0], month_weeks[-1][-1])
    ).select_related("category"):
        month_tasks.setdefault(task.planned_date, []).append(task)

    first_day = date(year, month, 1)
    return {
        "selected_day": selected_day,
        "month_date": first_day,
        "month_weeks": month_weeks,
        "month_tasks": month_tasks,
        "previous_month": first_day - timedelta(days=1),
        "next_month": date(year, month, calendar_module.monthrange(year, month)[1]) + timedelta(days=1),
    }


def dashboard(request):
    today = date.today()
    calendar_data = _dashboard_calendar(request, today)
    selected_day = calendar_data["selected_day"]

    tasks = Task.objects.filter(planned_date=selected_day).select_related("category")
    habits = list(Habit.objects.filter(active=True))
    for habit in habits:
        habit.completed_today = habit.completed_on(today)
    total_tasks = tasks.count()
    completed_tasks = tasks.filter(status="done").count()
    week_end = today + timedelta(days=6 - today.weekday())
    week_start = today - timedelta(days=today.weekday())
    sport_sessions = WorkoutSession.objects.filter(
        session_date__range=(week_start, week_start + timedelta(days=6)), status="completed"
    )
    next_session = WorkoutSession.objects.filter(session_date__gte=today, status="planned").first()

    # Courbe : % de tâches terminées sur les 7 derniers jours
    day_names = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    chart_days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    counts = {day: [0, 0] for day in chart_days}  # [total, terminées]
    for planned, status in Task.objects.filter(
        planned_date__range=(chart_days[0], today)
    ).values_list("planned_date", "status"):
        counts[planned][0] += 1
        if status == "done":
            counts[planned][1] += 1
    progress_chart = {
        "labels": [f"{day_names[day.weekday()]} {day.day}" for day in chart_days],
        "values": [
            round(counts[day][1] / counts[day][0] * 100) if counts[day][0] else 0
            for day in chart_days
        ],
    }

    return render(request, "planner/dashboard.html", {
        "today": today,
        "tasks": tasks,
        "habits": habits,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "remaining_tasks": total_tasks - completed_tasks,
        "task_progress": round(completed_tasks / total_tasks * 100) if total_tasks else 0,
        "weekly_goals": Goal.objects.filter(status="active").filter(
            Q(target_date__range=(today, week_end)) | Q(target_date__isnull=True)
        )[:4],
        "habit_done": sum(h.completed_today for h in habits),
        "sport_sessions_count": sport_sessions.count(),
        "next_sport_session": next_session,
        "progress_chart": progress_chart,
        "weight_reminder": weight_reminder(physical_profile(), today),
        **calendar_data,
    })


def settings_page(request):
    category_form = CategoryForm(request.POST or None)
    if request.method == "POST" and category_form.is_valid():
        category_form.save()
        messages.success(request, "Catégorie ajoutée.")
        return redirect("planner:settings")
    return render(request, "planner/settings.html", {"categories": Category.objects.all(), "category_form": category_form})