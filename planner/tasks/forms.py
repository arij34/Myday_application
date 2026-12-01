from django import forms

from planner.core.forms import DateInput

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = "__all__"
        widgets = {"planned_date": DateInput(), "due_date": DateInput()}
        labels = {
            "title": "Titre", "description": "Description", "category": "Catégorie",
            "priority": "Priorité", "status": "Statut", "repetition": "Répétition",
            "notes": "Notes complémentaires", "planned_date": "Date de réalisation",
            "due_date": "Date limite", "goal": "Objectif associé",
        }
        help_texts = {
            "title": "Le nom court de la tâche. Exemple : Réviser le module Mobile.",
            "description": "Les détails de ce que vous devez faire. Exemple : Réviser le chapitre 2 et faire les exercices.",
            "category": "Le domaine de la tâche. Exemple : Études, Sport, Santé ou Personnel.",
            "planned_date": "Le jour où vous souhaitez réaliser la tâche.",
            "due_date": "La date limite, si la tâche en a une.",
            "priority": "L'importance de la tâche. Exemple : Haute, Moyenne ou Basse.",
            "status": "L'état d'avancement : À faire, En cours ou Terminée.",
            "repetition": "Indique si la tâche revient régulièrement : aucune, quotidienne ou hebdomadaire.",
            "notes": "Un complément utile, un lien local ou une précision à retenir.",
            "goal": "Facultatif : l'objectif auquel cette tâche contribue.",
        }


class WeeklyTaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "priority", "status"]
        labels = {"title": "Titre", "priority": "Priorité", "status": "Statut"}