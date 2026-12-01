from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Goal(models.Model):
    CATEGORY_CHOICES = [
        ("educational", "Éducation"),
        ("personal", "Personnel"),
        ("sport", "Sport"),
        ("health", "Santé"),
    ]
    STATUS_CHOICES = [("active", "Actif"), ("completed", "Terminé"), ("paused", "En pause")]
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="personal")
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    progress = models.PositiveSmallIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["status", "target_date", "-created_at"]

    def __str__(self):
        return self.title


class GoalMilestone(models.Model):
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name="milestones")
    title = models.CharField(max_length=160)
    completed = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title