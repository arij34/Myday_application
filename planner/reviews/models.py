from django.core.validators import MaxValueValidator
from django.db import models


class DailyJournal(models.Model):
    mood = models.CharField(max_length=30, blank=True)
    date = models.DateField(unique=True)
    activities = models.TextField(blank=True)
    achievements = models.TextField(blank=True)
    gratitude = models.TextField(blank=True)
    difficulties = models.TextField(blank=True)
    tomorrow = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"Journal du {self.date:%d/%m/%Y}"


class WeeklyReview(models.Model):
    SATISFACTION_CHOICES = [
        ("yes", "Oui"), ("mostly", "Plutôt oui"), ("mixed", "Mitigée"), ("no", "Non"),
    ]
    week_start = models.DateField(unique=True)
    satisfaction = models.CharField(max_length=10, choices=SATISFACTION_CHOICES, blank=True)
    satisfaction_note = models.TextField(blank=True)
    achievements = models.TextField(blank=True)
    improvements = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-week_start"]

    def __str__(self):
        return f"Bilan de la semaine du {self.week_start:%d/%m/%Y}"

    def achievements_list(self):
        return [line.strip(" -*•\t") for line in self.achievements.splitlines() if line.strip(" -*•\t")]


class WeeklyBilan(models.Model):
    MOOD_CHOICES = [
        ("great", "Excellente"),
        ("good", "Bonne"),
        ("neutral", "Moyenne"),
        ("low", "Difficile"),
        ("bad", "Très difficile"),
    ]

    week_start = models.DateField(unique=True)  # toujours le lundi de la semaine
    review_date = models.DateField(null=True, blank=True)
    mood = models.CharField(max_length=10, choices=MOOD_CHOICES, blank=True)

    achievements = models.TextField(blank=True)
    proud_of = models.TextField(blank=True)
    habit_kept = models.TextField(blank=True)

    goals_achieved = models.TextField(blank=True)
    goals_missed = models.TextField(blank=True)
    tasks_to_postpone = models.TextField(blank=True)

    obstacles = models.TextField(blank=True)
    time_wasted = models.TextField(blank=True)
    to_improve = models.TextField(blank=True)

    gratitude = models.TextField(blank=True)

    lessons = models.TextField(blank=True)
    change_next_week = models.TextField(blank=True)

    rating = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(10)])
    summary_word = models.CharField(max_length=80, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-week_start"]

    def __str__(self):
        return f"Bilan de la semaine du {self.week_start:%d/%m/%Y}"



class MonthlyBilan(models.Model):
    MOOD_CHOICES = [
        ("great", "Excellente"),
        ("good", "Bonne"),
        ("neutral", "Moyenne"),
        ("low", "Difficile"),
        ("bad", "Très difficile"),
    ]

    month_start = models.DateField(unique=True)  # toujours le 1er du mois
    review_date = models.DateField(null=True, blank=True)
    mood = models.CharField(max_length=10, choices=MOOD_CHOICES, blank=True)

    achievements_personal = models.TextField(blank=True)
    achievements_academic = models.TextField(blank=True)
    achievements_sport = models.TextField(blank=True)
    achievements_spiritual = models.TextField(blank=True)
    proud_of = models.TextField(blank=True)

    goals_achieved = models.TextField(blank=True)
    goals_missed = models.TextField(blank=True)
    goals_why = models.TextField(blank=True)

    difficulties = models.TextField(blank=True)
    obstacles = models.TextField(blank=True)
    to_improve = models.TextField(blank=True)

    gratitude = models.TextField(blank=True)

    learned_about_self = models.TextField(blank=True)
    life_changes = models.TextField(blank=True)
    habits_developed = models.TextField(blank=True)

    start_state = models.TextField(blank=True)
    current_state = models.TextField(blank=True)
    progress_proud = models.TextField(blank=True)

    next_priorities = models.TextField(blank=True)
    next_goals = models.TextField(blank=True)
    next_changes = models.TextField(blank=True)

    rating = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(10)])
    summary_word = models.CharField(max_length=80, blank=True)
    message_future_self = models.TextField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-month_start"]

    def __str__(self):
        return f"Bilan du mois de {self.month_start:%m/%Y}"