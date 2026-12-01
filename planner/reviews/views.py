import calendar as calendar_module
from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import JournalForm, MonthlyBilanForm, WeeklyBilanForm
from .models import DailyJournal, MonthlyBilan, WeeklyBilan


def journal(request, day=None):
    requested_day = day
    try:
        selected_day = date.fromisoformat(requested_day) if requested_day else date.today()
    except ValueError:
        messages.error(request, "La date du journal est invalide.")
        selected_day = date.today()
    entry, _ = DailyJournal.objects.get_or_create(date=selected_day)
    form = JournalForm(request.POST or None, instance=entry)
    if form.is_valid():
        form.save()
        messages.success(request, "Journal enregistré.")
        return redirect("planner:journal_date", day=selected_day.isoformat())
    journal_dates = set(DailyJournal.objects.values_list("date", flat=True))
    return render(request, "planner/journal.html", {
        "form": form, "entries": DailyJournal.objects.all()[:10], "today": entry.date,
        "previous_day": selected_day - timedelta(days=1), "next_day": selected_day + timedelta(days=1),
        "journal_dates": journal_dates,
    })


def weekly_bilan(request, week=None):
    today = date.today()
    try:
        requested = date.fromisoformat(week) if week else today
    except ValueError:
        messages.error(request, "La semaine sélectionnée est invalide.")
        requested = today
    start = requested - timedelta(days=requested.weekday())  # lundi
    end = start + timedelta(days=6)

    bilan = WeeklyBilan.objects.filter(week_start=start).first() or WeeklyBilan(
        week_start=start, review_date=today
    )
    form = WeeklyBilanForm(request.POST or None, instance=bilan)
    if form.is_valid():
        form.save()
        messages.success(request, "Bilan enregistré.")
        return redirect("planner:bilan_week", week=start.isoformat())
    return render(request, "planner/bilan.html", {
        "form": form,
        "week_start": start,
        "week_end": end,
        "previous_week": start - timedelta(days=7),
        "next_week": start + timedelta(days=7),
        "is_current_week": start == today - timedelta(days=today.weekday()),
        "bilans": WeeklyBilan.objects.all()[:10],
    })


def monthly_bilan(request, month=None):
    """Bilan mensuel : `month` au format AAAA-MM (mois courant par défaut)."""
    today = date.today()
    try:
        requested = date.fromisoformat(f"{month}-01") if month else today
    except ValueError:
        messages.error(request, "Le mois sélectionné est invalide.")
        requested = today
    start = requested.replace(day=1)
    end = start.replace(day=calendar_module.monthrange(start.year, start.month)[1])

    bilan = MonthlyBilan.objects.filter(month_start=start).first() or MonthlyBilan(
        month_start=start, review_date=today
    )
    form = MonthlyBilanForm(request.POST or None, instance=bilan)
    if form.is_valid():
        form.save()
        messages.success(request, "Bilan mensuel enregistré.")
        return redirect("planner:bilan_mensuel_month", month=start.strftime("%Y-%m"))
    return render(request, "planner/bilan_mensuel.html", {
        "form": form,
        "month_start": start,
        "month_end": end,
        "previous_month": (start - timedelta(days=1)).replace(day=1),
        "next_month": end + timedelta(days=1),
        "is_current_month": start == today.replace(day=1),
        "bilans": MonthlyBilan.objects.all()[:12],
    })