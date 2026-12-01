from django.db import models


class PhysicalProfile(models.Model):
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    height_cm = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    target_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weight_updated_at = models.DateField(null=True, blank=True)
    training_days = models.CharField(max_length=30, blank=True, help_text="Exemple : 0,2,4")

    def bmi(self):
        if not self.weight_kg or not self.height_cm:
            return None
        return round(float(self.weight_kg) / (float(self.height_cm) / 100) ** 2, 1)

    def bmi_label(self):
        value = self.bmi()
        if value is None:
            return "Données insuffisantes"
        if value < 18.5:
            return "Insuffisance pondérale"
        if value < 25:
            return "Corpulence habituelle"
        if value < 30:
            return "Surpoids indicatif"
        return "Obésité indicative"


class WeightMeasurement(models.Model):
    profile = models.ForeignKey(PhysicalProfile, on_delete=models.CASCADE, related_name="measurements")
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    measured_at = models.DateField()

    class Meta:
        ordering = ["measured_at"]

    def bmi(self):
        if not self.profile.height_cm:
            return None
        return round(float(self.weight_kg) / (float(self.profile.height_cm) / 100) ** 2, 1)


class WorkoutSession(models.Model):
    TYPE_CHOICES = [
        ("push", "Push (poitrine, épaules, triceps)"),
        ("pull", "Pull (dos, biceps)"),
        ("legs", "Leg (jambes, fessiers)"),
        ("cardio", "Cardio"),
        ("strength", "Musculation"),
        ("musculation", "Musculation"),
        ("jambes", "Jambes"),
        ("haut_du_corps", "Haut du corps"),
        ("abdominaux", "Abdominaux"),
        ("yoga", "Yoga"),
        ("autre", "Autre"),
        ("other", "Autre"),
    ]
    STATUS_CHOICES = [("planned", "Prévue"), ("completed", "Terminée"), ("cancelled", "Annulée")]
    title = models.CharField(max_length=160, blank=True)
    session_date = models.DateField()
    session_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="push")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="planned")
    duration_minutes = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-session_date", "-created_at"]

    def __str__(self):
        return f"{self.title or self.get_session_type_display()} · {self.session_date:%d/%m/%Y}"


class Exercise(models.Model):
    TYPE_CHOICES = [
        ("strength", "Musculation"), ("warmup", "Échauffement"),
        ("cardio", "Cardio"), ("stretching", "Étirement"),
    ]
    name = models.CharField(max_length=120, unique=True)
    exercise_type = models.CharField(max_length=12, choices=TYPE_CHOICES, default="strength")
    muscle_group = models.CharField(max_length=80, blank=True)
    duration_hint_minutes = models.PositiveIntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    personal_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class WorkoutExercise(models.Model):
    EXERCISE_TYPE_CHOICES = [
        ("warmup", "Échauffement"), ("strength", "Musculation"),
        ("cardio", "Cardio"), ("stretching", "Étirement"),
    ]
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name="exercises")
    library_exercise = models.ForeignKey(
        Exercise, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="workout_entries",
    )
    name = models.CharField(max_length=120)
    exercise_type = models.CharField(max_length=12, choices=EXERCISE_TYPE_CHOICES, default="strength")
    sets = models.PositiveIntegerField(null=True, blank=True)
    repetitions = models.PositiveIntegerField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    load_kg = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]


class WorkoutSet(models.Model):
    exercise = models.ForeignKey(WorkoutExercise, on_delete=models.CASCADE, related_name="sets_detail")
    set_number = models.PositiveIntegerField()
    repetitions = models.PositiveIntegerField(null=True, blank=True)
    load_kg = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ["set_number", "id"]
        constraints = [
            models.UniqueConstraint(fields=["exercise", "set_number"], name="unique_workout_set_number"),
        ]