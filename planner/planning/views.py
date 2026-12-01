import calendar as calendar_module
from datetime import date, timedelta

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from planner.goals.models import Goal
from planner.tasks.forms import WeeklyTaskForm
from planner.tasks.models import Task


def week(request):
    requested_start = request.GET.get("week")
    try:
        start = date.fromisoformat(requested_start) if requested_start else date.today() - timedelta(days=date.today().weekday())
        start -= timedelta(days=start.weekday())
    except ValueError:
        start = date.today() - timedelta(days=date.today().weekday())
        messages.error(request, "La semaine sélectionnée est invalide.")
    days = [(start + timedelta(days=i)) for i in range(7)]
    day_tasks = [(day, Task.objects.filter(planned_date=day).select_related("category")) for day in days]
    end = days[-1]
    weekly_tasks = Task.objects.filter(planned_date__range=(start, end))
    total = weekly_tasks.count()
    completed = weekly_tasks.filter(status="done").count()
    return render(request, "planner/week.html", {
        "days": day_tasks, "week_start": start, "previous_week": start - timedelta(days=7),
        "next_week": start + timedelta(days=7), "unplanned": Task.objects.filter(planned_date__isnull=True),
        "goals": Goal.objects.filter(status="active").filter(Q(target_date__range=(start, end)) | Q(target_date__isnull=True)),
        "weekly_total": total, "weekly_completed": completed,
        "weekly_remaining": total - completed,
        "weekly_progress": round(completed / total * 100) if total else 0,
    })


def calendar_view(request):
    today = date.today()
    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
        if month not in range(1, 13):
            raise ValueError
        selected_day = date.fromisoformat(request.GET.get("day", today.isoformat()))
    except (TypeError, ValueError):
        messages.error(request, "La date du calendrier est invalide.")
        year, month, selected_day = today.year, today.month, today
    month_days = calendar_module.Calendar(firstweekday=0).monthdatescalendar(year, month)
    visible_start = month_days[0][0]
    visible_end = month_days[-1][-1]
    month_tasks = Task.objects.filter(
        planned_date__range=(visible_start, visible_end)
    ).select_related("category").order_by("status", "priority", "planned_date")
    tasks_by_day = {}
    for task in month_tasks:
        tasks_by_day.setdefault(task.planned_date, []).append(task)
    selected_tasks = tasks_by_day.get(selected_day, [])
    previous_month = date(year, month, 1) - timedelta(days=1)
    next_month = date(year, month, calendar_module.monthrange(year, month)[1]) + timedelta(days=1)
    week_start = selected_day - timedelta(days=selected_day.weekday())
    week_dates = [week_start + timedelta(days=index) for index in range(7)]
    return render(request, "planner/calendar.html", {
        "month_weeks": month_days,
        "month_tasks": tasks_by_day,
        "selected_day": selected_day,
        "selected_tasks": selected_tasks,
        "today": today,
        "month_date": date(year, month, 1),
        "previous_month": previous_month,
        "next_month": next_month,
        "week_dates": week_dates,
        "unplanned": Task.objects.filter(planned_date__isnull=True).select_related("category"),
    })


@require_POST
def calendar_add_task(request):
    selected_day = request.POST.get("planned_date", "")
    try:
        planned_date = date.fromisoformat(selected_day)
    except ValueError:
        messages.error(request, "La date de la tâche est invalide.")
        return redirect("planner:calendar")
    form = WeeklyTaskForm(request.POST)
    if form.is_valid():
        task = form.save(commit=False)
        task.planned_date = planned_date
        task.save()
        messages.success(request, "Tâche ajoutée au calendrier.")
    else:
        messages.error(request, "Impossible d'ajouter cette tâche.")
    return redirect(
        f"{redirect('planner:calendar').url}?year={planned_date.year}&month={planned_date.month}"
        f"&day={planned_date.isoformat()}"
    )


@require_POST
def week_move_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    target = request.POST.get("planned_date", "")
    try:
        task.planned_date = date.fromisoformat(target) if target else None
    except ValueError:
        messages.error(request, "La date de déplacement est invalide.")
    else:
        task.save(update_fields=["planned_date"])
        messages.success(request, "Tâche déplacée.")
    return redirect(request.META.get("HTTP_REFERER", "planner:week"))


@require_POST
def week_add_task(request, day):
    try:
        planned_date = date.fromisoformat(day)
    except ValueError:
        messages.error(request, "La date de la journée est invalide.")
        return redirect("planner:week")
    form = WeeklyTaskForm(request.POST)
    if form.is_valid():
        task = form.save(commit=False)
        task.planned_date = planned_date
        task.save()
        messages.success(request, "Tâche ajoutée au planning.")
    else:
        messages.error(request, "Impossible d'ajouter cette tâche.")
    return redirect(f"{redirect('planner:week').url}?week={planned_date - timedelta(days=planned_date.weekday())}")