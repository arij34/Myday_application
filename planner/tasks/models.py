from django.db import models

from planner.core.models import Category
from planner.goals.models import Goal


class Task(models.Model):
    PRIORITY_CHOICES = [("low", "Basse"), ("normal", "Moyenne"), ("high", "Haute")]
    STATUS_CHOICES = [("todo", "À faire"), ("doing", "En cours"), ("done", "Terminée")]
    REPETITION_CHOICES = [
        ("none", "Aucune"),
        ("daily", "Quotidienne"),
        ("weekly", "Hebdomadaire"),
    ]
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="normal")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="todo")
    repetition = models.CharField(max_length=10, choices=REPETITION_CHOICES, default="none", blank=True)
    notes = models.TextField(blank=True)
    planned_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    goal = models.ForeignKey(Goal, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["status", "-priority", "planned_date", "-created_at"]

    def __str__(self):
        return self.title