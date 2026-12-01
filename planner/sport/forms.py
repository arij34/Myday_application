import json
from datetime import date

from django import forms
from django.forms import inlineformset_factory

from planner.core.forms import DateInput

from .models import (
    Exercise, PhysicalProfile, WeightMeasurement, WorkoutExercise, WorkoutSession,
)


class PhysicalProfileForm(forms.ModelForm):
    class Meta:
        model = PhysicalProfile
        fields = ["weight_kg", "height_cm", "target_weight_kg", "weight_updated_at", "training_days"]
        widgets = {"weight_updated_at": DateInput()}
        labels = {
            "weight_kg": "Poids actuel (kg)", "height_cm": "Taille (cm)",
            "target_weight_kg": "Objectif de poids (kg)", "weight_updated_at": "Date de mise à jour",
            "training_days": "Jours d'entraînement habituels",
        }

    def clean_training_days(self):
        value = self.cleaned_data["training_days"]
        if value:
            days = value.split(",")
            if any(not item.strip().isdigit() or int(item.strip()) not in range(7) for item in days):
                raise forms.ValidationError("Utilisez des jours de 0 à 6 séparés par des virgules.")
        return value


class WeightMeasurementForm(forms.ModelForm):
    class Meta:
        model = WeightMeasurement
        fields = ["weight_kg", "measured_at"]
        widgets = {"measured_at": DateInput()}
        labels = {"weight_kg": "Poids (kg)", "measured_at": "Date de la mesure"}


class WorkoutSessionForm(forms.ModelForm):
    SESSION_TITLES = {"push": "Push", "pull": "Pull", "legs": "Leg", "cardio": "Cardio"}

    class Meta:
        model = WorkoutSession
        fields = ["session_date", "session_type", "status", "duration_minutes", "notes"]
        widgets = {"session_date": DateInput()}
        labels = {
            "session_date": "Date de la séance", "session_type": "Type de séance",
            "status": "Statut", "duration_minutes": "Durée (minutes)", "notes": "Notes personnelles",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Nouvelle séance : la date du jour est proposée par défaut
        if not self.instance.pk:
            self.fields["session_date"].initial = date.today

    def clean_duration_minutes(self):
        value = self.cleaned_data["duration_minutes"]
        if value < 0 or value > 1440:
            raise forms.ValidationError("La durée doit être comprise entre 0 et 1440 minutes.")
        return value

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.title:
            instance.title = self.SESSION_TITLES.get(
                instance.session_type, instance.get_session_type_display()
            )
        if commit:
            instance.save()
        return instance


class WorkoutExerciseForm(forms.ModelForm):
    library_exercise = forms.ModelChoiceField(
        queryset=Exercise.objects.all(), required=False, label="Exercice de la bibliothèque",
    )
    exercise_type = forms.ChoiceField(
        choices=WorkoutExercise.EXERCISE_TYPE_CHOICES, required=False, initial="strength",
        label="Type d'exercice", widget=forms.HiddenInput(),
    )
    position = forms.IntegerField(required=False, widget=forms.HiddenInput())
    series_data = forms.CharField(required=False, widget=forms.HiddenInput())

    class Meta:
        model = WorkoutExercise
        fields = ["library_exercise", "name", "exercise_type", "sets", "repetitions", "duration_minutes", "load_kg", "notes", "position", "series_data"]
        widgets = {"position": forms.HiddenInput(), "name": forms.HiddenInput()}
        labels = {
            "name": "Exercice", "exercise_type": "Type", "sets": "Séries", "repetitions": "Répétitions",
            "duration_minutes": "Durée (min)", "load_kg": "Charge (kg)", "notes": "Notes", "position": "Ordre",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].required = False
        self.fields["exercise_type"].required = False
        if self.instance and self.instance.pk:
            self.fields["series_data"].initial = json.dumps([
                {
                    "set_number": item.set_number,
                    "repetitions": item.repetitions,
                    "load_kg": str(item.load_kg) if item.load_kg is not None else "",
                }
                for item in self.instance.sets_detail.all()
            ])

    def clean_series_data(self):
        value = self.cleaned_data.get("series_data", "")
        if not value:
            return "[]"
        try:
            series = json.loads(value)
        except json.JSONDecodeError as exc:
            raise forms.ValidationError("Le détail des séries est invalide.") from exc
        if not isinstance(series, list) or any(not isinstance(item, dict) for item in series):
            raise forms.ValidationError("Le détail des séries est invalide.")
        return json.dumps(series)

    def clean(self):
        cleaned = super().clean()
        library_exercise = cleaned.get("library_exercise")
        name = cleaned.get("name")
        if self.has_changed() and not library_exercise and not name:
            self.add_error(None, "Sélectionnez un exercice de la bibliothèque.")
        if library_exercise:
            cleaned["name"] = library_exercise.name
            cleaned["exercise_type"] = library_exercise.exercise_type
        return cleaned


class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = ["name", "exercise_type", "muscle_group", "duration_hint_minutes", "description", "personal_notes"]
        widgets = {
            "muscle_group": forms.TextInput(attrs={"placeholder": "Ex. : Fessiers, Pectoraux, Dos…"}),
        }
        labels = {
            "name": "Nom de l'exercice", "exercise_type": "Type d'exercice",
            "muscle_group": "Groupe musculaire", "description": "Description",
            "duration_hint_minutes": "Durée habituelle (min)",
            "personal_notes": "Notes personnelles",
        }


WorkoutExerciseFormSet = inlineformset_factory(
    WorkoutSession, WorkoutExercise, form=WorkoutExerciseForm,
    extra=1, can_delete=True,
)