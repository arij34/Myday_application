from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import HabitForm
from .models import Habit, HabitCompletion


def habits(request):
    today = date.today()
    requested_day = request.GET.get("day", "")
    try:
        selected_day = date.fromisoformat(requested_day) if requested_day else today
    except ValueError:
        selected_day = today
        messages.error(request, "La date sélectionnée est invalide.")
    if selected_day > today:
        selected_day = today
        messages.error(request, "Le suivi d'une date future n'est pas disponible.")
    week_start = selected_day - timedelta(days=selected_day.weekday())
    week_dates = [week_start + timedelta(days=index) for index in range(7)]
    habit_list = list(Habit.objects.filter(active=True))
    for habit in habit_list:
        habit_week_completions = habit.completions.filter(date__range=(week_start, week_dates[-1]))
        habit.completed_selected_day = (
            habit_week_completions.exists() if habit.frequency == "weekly"
            else habit.completed_on(selected_day)
        )
        habit.can_complete_selected_day = habit.can_complete_on(selected_day)
        habit.completed_today = habit.completed_on(today)
        habit.rate = habit.completion_rate(week_start, week_dates[-1])
        habit.streak = habit.current_streak(today)
        habit.week_status = [habit.completed_on(day) for day in week_dates]
        if habit.frequency == "weekly":
            habit.rate = 100 if habit_week_completions.exists() else 0
    return render(request, "planner/habits.html", {
        "habits": habit_list, "today": today, "selected_day": selected_day,
        "previous_day": selected_day - timedelta(days=1),
        "next_day": selected_day + timedelta(days=1),
        "week_dates": week_dates,
        "week_done": HabitCompletion.objects.filter(date__range=(week_start, week_dates[-1])).count(),
    })


def habit_create(request):
    form = HabitForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Habitude créée.")
        return redirect("planner:habits")
    return render(request, "planner/form.html", {"form": form, "title": "Nouvelle habitude", "back": "planner:habits"})


def habit_edit(request, pk):
    habit = get_object_or_404(Habit, pk=pk)
    form = HabitForm(request.POST or None, instance=habit)
    if form.is_valid():
        form.save()
        messages.success(request, "Habitude mise à jour.")
        return redirect("planner:habits")
    return render(request, "planner/form.html", {"form": form, "title": "Modifier l'habitude", "back": "planner:habits"})


@require_POST
def habit_delete(request, pk):
    get_object_or_404(Habit, pk=pk).delete()
    messages.success(request, "Habitude supprimée.")
    return redirect("planner:habits")


@require_POST
def habit_complete(request, pk):
    habit = get_object_or_404(Habit, pk=pk)
    requested_day = request.POST.get("selected_day", "")
    try:
        selected_day = date.fromisoformat(requested_day) if requested_day else date.today()
    except ValueError:
        messages.error(request, "La date sélectionnée est invalide.")
        return redirect("planner:habits")
    if selected_day > date.today():
        messages.error(request, "Une habitude ne peut pas être validée à une date future.")
        return redirect(f"{redirect('planner:habits').url}?day={date.today().isoformat()}")
    if not habit.can_complete_on(selected_day):
        messages.error(request, "Cette habitude peut uniquement être validée le vendredi.")
        return redirect(f"{redirect('planner:habits').url}?day={selected_day.isoformat()}")

    if habit.frequency == "weekly":
        week_start = selected_day - timedelta(days=selected_day.weekday())
        week_end = week_start + timedelta(days=6)
        completion = habit.completions.filter(date__range=(week_start, week_end)).first()
        if completion:
            completion.delete()
        else:
            HabitCompletion.objects.create(habit=habit, date=selected_day)
    else:
        completion, created = HabitCompletion.objects.get_or_create(habit=habit, date=selected_day)
        if not created:
            completion.delete()
    return redirect(f"{redirect('planner:habits').url}?day={selected_day.isoformat()}")