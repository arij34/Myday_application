from django import forms

from .models import Habit


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = "__all__"
        labels = {"name": "Nom", "description": "Description", "frequency": "Fréquence", "custom_days": "Jours personnalisés", "active": "Active"}