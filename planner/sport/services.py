import json
from datetime import timedelta

from .models import PhysicalProfile, WorkoutSession, WorkoutSet

WEIGHT_REMINDER_DAYS = 15


def physical_profile():
    return PhysicalProfile.objects.first() or PhysicalProfile.objects.create()


def sport_stats(today):
    """Statistiques des séances terminées : 8 dernières semaines et répartition par type."""
    completed = WorkoutSession.objects.filter(status="completed")
    week_start = today - timedelta(days=today.weekday())
    weeks = [week_start - timedelta(weeks=i) for i in range(7, -1, -1)]
    labels, sessions_per_week = [], []
    for start in weeks:
        labels.append(start.strftime("%d/%m"))
        sessions_per_week.append(
            completed.filter(session_date__range=(start, start + timedelta(days=6))).count()
        )

    type_names = dict(WorkoutSession.TYPE_CHOICES)
    type_counts = {}
    durations = []
    for session_type, minutes in completed.values_list("session_type", "duration_minutes"):
        name = type_names.get(session_type, session_type)
        type_counts[name] = type_counts.get(name, 0) + 1
        if minutes:
            durations.append(minutes)

    return {
        "month_count": completed.filter(
            session_date__year=today.year, session_date__month=today.month
        ).count(),
        "eight_weeks_count": sum(sessions_per_week),
        "average_duration": round(sum(durations) / len(durations)) if durations else None,
        "top_type": max(type_counts, key=type_counts.get) if type_counts else None,
        "total": sum(type_counts.values()),
        "chart": {
            "labels": labels,
            "sessions": sessions_per_week,
            "type_labels": list(type_counts.keys()),
            "type_values": list(type_counts.values()),
        },
    }


def weight_reminder(profile, today):
    """Rappel de pesée : état 'none', 'due' (à faire) ou 'ok' (à jour)."""
    dates = list(profile.measurements.values_list("measured_at", flat=True))
    if profile.weight_updated_at:
        dates.append(profile.weight_updated_at)
    if not dates:
        return {"state": "none"}
    last = max(dates)
    next_date = last + timedelta(days=WEIGHT_REMINDER_DAYS)
    days_left = (next_date - today).days
    return {
        "state": "due" if days_left <= 0 else "ok",
        "last_date": last,
        "next_date": next_date,
        "days_left": days_left,
        "days_since": (today - last).days,
    }


def sync_profile_weight(profile):
    """Aligne le poids actuel du profil sur la mesure la plus récente."""
    latest = profile.measurements.order_by("-measured_at", "-id").first()
    profile.weight_kg = latest.weight_kg if latest else None
    profile.weight_updated_at = latest.measured_at if latest else None
    profile.save(update_fields=["weight_kg", "weight_updated_at"])


def save_exercise_sets(form, exercise):
    series = json.loads(form.cleaned_data.get("series_data") or "[]")
    WorkoutSet.objects.filter(exercise=exercise).delete()
    for index, item in enumerate(series, start=1):
        if not isinstance(item, dict):
            continue
        repetitions = item.get("repetitions")
        load_kg = item.get("load_kg")
        if repetitions in ("", None) and load_kg in ("", None):
            continue
        WorkoutSet.objects.create(
            exercise=exercise,
            set_number=index,
            repetitions=repetitions or None,
            load_kg=load_kg or None,
        )