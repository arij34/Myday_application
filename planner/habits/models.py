from datetime import timedelta

from django.db import models


class Habit(models.Model):
    FREQUENCY_CHOICES = [
        ("daily", "Quotidienne"),
        ("weekly", "Hebdomadaire"),
        ("custom", "Personnalisée"),
    ]
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    frequency = models.CharField(max_length=12, choices=FREQUENCY_CHOICES, default="daily")
    custom_days = models.CharField(max_length=30, blank=True, help_text="Exemple : Mon, Wed, Fri")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def completed_on(self, date):
        return self.completions.filter(date=date).exists()

    def can_complete_on(self, date):
        if not self.custom_days:
            return True
        allowed_days = {
            "monday": 0, "mon": 0, "lundi": 0,
            "tuesday": 1, "tue": 1, "mardi": 1,
            "wednesday": 2, "wed": 2, "mercredi": 2,
            "thursday": 3, "thu": 3, "jeudi": 3,
            "friday": 4, "fri": 4, "vendredi": 4,
            "saturday": 5, "sat": 5, "samedi": 5,
            "sunday": 6, "sun": 6, "dimanche": 6,
        }
        return date.weekday() in {
            allowed_days[day.strip().lower()]
            for day in self.custom_days.split(",")
            if day.strip().lower() in allowed_days
        }

    def completion_rate(self, start_date, end_date):
        total_days = (end_date - start_date).days + 1
        return round(self.completions.filter(date__range=(start_date, end_date)).count() / total_days * 100) if total_days else 0

    def current_streak(self, end_date):
        streak = 0
        current = end_date
        while self.completed_on(current):
            streak += 1
            current -= timedelta(days=1)
        return streak


class HabitCompletion(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="completions")
    date = models.DateField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["habit", "date"], name="unique_habit_date")]
        ordering = ["-date"]