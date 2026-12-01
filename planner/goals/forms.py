from django import forms

from planner.core.forms import DateInput

from .models import Goal, GoalMilestone


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = "__all__"
        widgets = {"target_date": DateInput()}
        labels = {"title": "Titre", "description": "Description", "category": "Catégorie", "target_date": "Date cible", "status": "Statut", "progress": "Progression"}


class MilestoneForm(forms.ModelForm):
    position = forms.IntegerField(required=False, min_value=0, initial=0)

    class Meta:
        model = GoalMilestone
        fields = ["title", "position"]
        labels = {"title": "Titre de l'étape", "position": "Position"}