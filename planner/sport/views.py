import json
from datetime import date, timedelta

from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    ExerciseForm, PhysicalProfileForm, WeightMeasurementForm, WorkoutExerciseForm,
    WorkoutExerciseFormSet, WorkoutSessionForm,
)
from .models import (
    Exercise, WeightMeasurement, WorkoutExercise, WorkoutSession, WorkoutSet,
)
from .services import (
    physical_profile, save_exercise_sets, sport_stats, sync_profile_weight, weight_reminder,
)


def sport(request):
    profile = physical_profile()
    sessions = WorkoutSession.objects.prefetch_related("exercises").all()
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_days = [week_start + timedelta(days=i) for i in range(7)]
    training_days = {int(item.strip()) for item in profile.training_days.split(",") if item.strip().isdigit()}
    week_schedule = [(day, sessions.filter(session_date=day), day.weekday() in training_days) for day in week_days]
    measurements = list(profile.measurements.all())
    max_weight = max((float(item.weight_kg) for item in measurements), default=1)
    for measurement in measurements:
        measurement.chart_height = max(18, round(float(measurement.weight_kg) / max_weight * 100))

    weight_change = None
    if len(measurements) >= 2:
        weight_change = round(float(measurements[-1].weight_kg) - float(measurements[-2].weight_kg), 1)
    to_target = None
    if profile.weight_kg and profile.target_weight_kg:
        to_target = round(float(profile.weight_kg) - float(profile.target_weight_kg), 1)

    # Filtre de la liste des séances par type (n'affecte pas les statistiques)
    labels_by_type = dict(WorkoutSession.TYPE_CHOICES)
    used_types = WorkoutSession.objects.values_list("session_type", flat=True).distinct()
    type_choices, seen_labels = [], set()
    for value in used_types:
        label = labels_by_type.get(value, value)
        if label in seen_labels:
            continue
        seen_labels.add(label)
        type_choices.append((value, label))
    type_choices.sort(key=lambda item: item[1])

    selected_type = request.GET.get("type", "")
    if selected_type not in {value for value, _label in type_choices}:
        selected_type = ""
    listed_sessions = sessions.filter(session_type=selected_type) if selected_type else sessions

    return render(request, "planner/sport.html", {
        "profile": profile, "sessions": listed_sessions[:200], "week_days": week_days,
        "type_choices": type_choices, "selected_type": selected_type,
        "week_schedule": week_schedule, "measurements": measurements,
        "recent_measurements": list(reversed(measurements))[:10],
        "weight_reminder": weight_reminder(profile, today),
        "weight_change": weight_change,
        "to_target": to_target,
        "sport_stats": sport_stats(today),
        "bmi": profile.bmi(), "bmi_label": profile.bmi_label(),
        "week_session_count": sessions.filter(session_date__range=(week_start, week_days[-1]), status="completed").count(),
        "total_session_count": sessions.filter(status="completed").count(),
        "total_duration": sum(item.duration_minutes for item in sessions.filter(status="completed")),
        "profile_form": PhysicalProfileForm(instance=profile),
        "weight_form": WeightMeasurementForm(),
        "session_form": WorkoutSessionForm(),
        "exercise_form": WorkoutExerciseForm(),
        "progress_exercises": WorkoutExercise.objects.values_list("name", flat=True).distinct().order_by("name"),
        "recent_performances": WorkoutExercise.objects.filter(
            session__status="completed",
        ).select_related("session").order_by("-session__session_date", "-position")[:3],
        "library_exercise_count": Exercise.objects.count(),
    })


def exercise_library(request):
    exercises = Exercise.objects.all()
    query = request.GET.get("q", "").strip()
    exercise_type = request.GET.get("type", "")
    muscle_group = request.GET.get("muscle_group", "")
    if query:
        exercises = exercises.filter(name__icontains=query)
    if exercise_type:
        exercises = exercises.filter(exercise_type=exercise_type)
    if muscle_group:
        exercises = exercises.filter(muscle_group__icontains=muscle_group)
    return render(request, "planner/exercise_library.html", {
        "exercises": exercises, "query": query, "selected_type": exercise_type,
        "selected_muscle_group": muscle_group,
        "type_choices": Exercise.TYPE_CHOICES,
    })


def exercise_create(request):
    form = ExerciseForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Exercice ajouté à votre bibliothèque.")
        next_url = request.POST.get("next") or request.GET.get("next")
        if next_url and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        ):
            return redirect(next_url)
        return redirect("planner:exercise_library")
    return render(request, "planner/exercise_form.html", {
        "form": form, "title": "Nouvel exercice",
        "next": request.POST.get("next") or request.GET.get("next", ""),
    })


def exercise_edit(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk)
    form = ExerciseForm(request.POST or None, instance=exercise)
    if form.is_valid():
        form.save()
        messages.success(request, "Exercice mis à jour.")
        return redirect("planner:exercise_library")
    return render(request, "planner/exercise_form.html", {
        "form": form, "title": "Modifier l'exercice",
    })


@require_POST
def exercise_library_delete(request, pk):
    get_object_or_404(Exercise, pk=pk).delete()
    messages.success(request, "Exercice supprimé de la bibliothèque.")
    return redirect("planner:exercise_library")


def sport_profile(request):
    profile = physical_profile()
    form = PhysicalProfileForm(
        request.POST or None, instance=profile,
        initial={"weight_updated_at": date.today()},
    )
    if form.is_valid():
        profile = form.save(commit=False)
        if profile.weight_kg and not profile.weight_updated_at:
            profile.weight_updated_at = date.today()
        profile.save()
        if profile.weight_kg and profile.weight_updated_at:
            WeightMeasurement.objects.update_or_create(
                profile=profile, measured_at=profile.weight_updated_at,
                defaults={"weight_kg": profile.weight_kg},
            )
        messages.success(request, "Profil sportif enregistré.")
        return redirect("planner:sport")
    return render(request, "planner/sport_form.html", {"form": form, "title": "Profil physique"})


@require_POST
def weight_add(request):
    profile = physical_profile()
    form = WeightMeasurementForm(request.POST)
    if form.is_valid():
        measurement = form.save(commit=False)
        measurement.profile = profile
        measurement.save()
        profile.weight_kg = measurement.weight_kg
        profile.weight_updated_at = measurement.measured_at
        profile.save(update_fields=["weight_kg", "weight_updated_at"])
        messages.success(request, "Mesure enregistrée.")
    else:
        messages.error(request, "La mesure est invalide.")
    return redirect("planner:sport")


def weight_edit(request, pk):
    measurement = get_object_or_404(WeightMeasurement, pk=pk)
    form = WeightMeasurementForm(request.POST or None, instance=measurement)
    if form.is_valid():
        form.save()
        sync_profile_weight(measurement.profile)
        messages.success(request, "Mesure mise à jour.")
        return redirect("planner:sport")
    return render(request, "planner/form.html", {
        "form": form, "title": "Modifier la mesure", "back": "planner:sport",
    })


@require_POST
def weight_delete(request, pk):
    measurement = get_object_or_404(WeightMeasurement, pk=pk)
    profile = measurement.profile
    measurement.delete()
    sync_profile_weight(profile)
    messages.success(request, "Mesure supprimée.")
    return redirect("planner:sport")


def session_create(request):
    session = WorkoutSession()
    legacy_submission = request.method == "POST" and "exercises-TOTAL_FORMS" not in request.POST
    if legacy_submission:
        request.POST = request.POST.copy()
        if "session_date" not in request.POST:
            request.POST["session_date"] = date.today().isoformat()
        if not request.POST.get("title"):
            session_type = dict(WorkoutSession.TYPE_CHOICES).get(request.POST.get("session_type"), "Autre")
            request.POST["title"] = f"Séance {session_type}"
    if request.method == "POST" and request.POST.get("title"):
        session.title = request.POST["title"]
    form = WorkoutSessionForm(request.POST or None, instance=session)
    formset = WorkoutExerciseFormSet(request.POST or None, instance=session, prefix="exercises")
    if form.is_valid() and (legacy_submission or formset.is_valid()):
        with transaction.atomic():
            session = form.save()
            if not legacy_submission:
                for position, exercise_form in enumerate(formset.forms):
                    if not exercise_form.cleaned_data or exercise_form.cleaned_data.get("DELETE"):
                        continue
                    exercise = exercise_form.save(commit=False)
                    exercise.session = session
                    exercise.position = position
                    exercise.save()
                    save_exercise_sets(exercise_form, exercise)
        messages.success(request, "Séance enregistrée.")
        return redirect("planner:sport")
    return render(request, "planner/sport_form.html", {
        "form": form, "formset": formset, "title": "Nouvelle séance",
        "library_exercises": Exercise.objects.all(),
        "library_type_choices": Exercise.TYPE_CHOICES,
    })


def session_edit(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk)
    form = WorkoutSessionForm(request.POST or None, instance=session)
    formset = WorkoutExerciseFormSet(request.POST or None, instance=session, prefix="exercises")
    if form.is_valid() and formset.is_valid():
        with transaction.atomic():
            form.save()
            for position, exercise_form in enumerate(formset.forms):
                if not exercise_form.cleaned_data:
                    continue
                if exercise_form.cleaned_data.get("DELETE"):
                    if exercise_form.instance.pk:
                        exercise_form.instance.delete()
                    continue
                exercise = exercise_form.save(commit=False)
                exercise.position = position
                exercise.save()
                save_exercise_sets(exercise_form, exercise)
        messages.success(request, "Séance mise à jour.")
        return redirect("planner:sport")
    return render(request, "planner/sport_form.html", {
        "form": form, "formset": formset, "title": "Modifier la séance",
        "library_exercises": Exercise.objects.all(),
        "library_type_choices": Exercise.TYPE_CHOICES,
    })


@require_POST
def session_delete(request, pk):
    get_object_or_404(WorkoutSession, pk=pk).delete()
    messages.success(request, "Séance supprimée.")
    return redirect("planner:sport")


@require_POST
def session_duplicate(request, pk):
    source = get_object_or_404(
        WorkoutSession.objects.prefetch_related("exercises__sets_detail"), pk=pk,
    )
    try:
        new_date = date.fromisoformat(request.POST.get("session_date") or date.today().isoformat())
    except ValueError:
        messages.error(request, "La date de la nouvelle séance est invalide.")
        return redirect("planner:sport")
    with transaction.atomic():
        copy = WorkoutSession.objects.create(
            title=source.title, session_date=new_date, session_type=source.session_type,
            status="planned", duration_minutes=source.duration_minutes, notes=source.notes,
        )
        for exercise in source.exercises.all():
            new_exercise = WorkoutExercise.objects.create(
                session=copy, library_exercise=exercise.library_exercise, name=exercise.name,
                exercise_type=exercise.exercise_type, sets=exercise.sets,
                repetitions=exercise.repetitions, duration_minutes=exercise.duration_minutes,
                load_kg=exercise.load_kg, notes=exercise.notes, position=exercise.position,
            )
            for item in exercise.sets_detail.all():
                WorkoutSet.objects.create(
                    exercise=new_exercise, set_number=item.set_number,
                    repetitions=item.repetitions, load_kg=item.load_kg,
                )
    messages.success(request, f"Séance dupliquée au {new_date:%d/%m/%Y}.")
    return redirect("planner:sport")


@require_POST
def session_reorder(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk)
    try:
        order = [int(item) for item in json.loads(request.body).get("order", [])]
    except (ValueError, TypeError, AttributeError):
        return JsonResponse({"ok": False}, status=400)
    existing = set(session.exercises.values_list("pk", flat=True))
    if set(order) != existing or len(order) != len(existing):
        return JsonResponse({"ok": False}, status=400)
    with transaction.atomic():
        for position, exercise_pk in enumerate(order):
            WorkoutExercise.objects.filter(pk=exercise_pk, session=session).update(position=position)
    return JsonResponse({"ok": True})


@require_POST
def exercise_add(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk)
    form = WorkoutExerciseForm(request.POST)
    if form.is_valid():
        exercise = form.save(commit=False)
        exercise.session = session
        exercise.position = session.exercises.count()
        exercise.save()
        save_exercise_sets(form, exercise)
        messages.success(request, "Exercice ajouté.")
    else:
        messages.error(request, "Les informations de l'exercice sont invalides.")
    return redirect("planner:sport")


@require_POST
def exercise_delete(request, pk):
    exercise = get_object_or_404(WorkoutExercise, pk=pk)
    exercise.delete()
    messages.success(request, "Exercice supprimé.")
    return redirect(request.META.get("HTTP_REFERER", "planner:sport"))


def session_detail(request, pk):
    session = get_object_or_404(
        WorkoutSession.objects.prefetch_related("exercises__sets_detail"), pk=pk,
    )
    return render(request, "planner/session_detail.html", {"session": session})


def exercise_progress(request):
    selected_name = request.GET.get("exercise", "").strip()
    exercise_names = WorkoutExercise.objects.values_list("name", flat=True).distinct().order_by("name")
    exercises = WorkoutExercise.objects.select_related("session").order_by("session__session_date", "position")
    if selected_name:
        exercises = exercises.filter(name__iexact=selected_name)
    start = request.GET.get("start", "")
    end = request.GET.get("end", "")
    if start:
        exercises = exercises.filter(session__session_date__gte=start)
    if end:
        exercises = exercises.filter(session__session_date__lte=end)
    entries = list(exercises)
    load_values = [float(item.load_kg) for item in entries if item.load_kg is not None]
    reps_values = [item.repetitions for item in entries if item.repetitions is not None]
    max_load_value = max(load_values, default=0)
    max_repetitions_value = max(reps_values, default=0)
    for entry in entries:
        entry.load_chart_height = round(float(entry.load_kg) / max_load_value * 100) if entry.load_kg and max_load_value else 0
        entry.repetitions_chart_height = round(entry.repetitions / max_repetitions_value * 100) if entry.repetitions and max_repetitions_value else 0
    return render(request, "planner/exercise_progress.html", {
        "entries": entries, "exercise_names": exercise_names, "selected_name": selected_name,
        "start": start, "end": end,
        "max_load": max_load_value if load_values else None,
        "max_repetitions": max_repetitions_value if reps_values else None,
        "last_entry": entries[-1] if entries else None,
    })


@require_POST
def session_complete(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk)
    session.status = "completed"
    session.save(update_fields=["status"])
    messages.success(request, "Séance marquée comme terminée.")
    return redirect("planner:sport")