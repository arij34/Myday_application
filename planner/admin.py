from django.contrib import admin
from .models import (
    Category, DailyJournal, Goal, GoalMilestone, Habit, HabitCompletion,
    Exercise, PhysicalProfile, Task, WeightMeasurement, WorkoutExercise, WorkoutSession, WorkoutSet,
)

admin.site.register([
    Category, Exercise, Goal, GoalMilestone, Task, Habit, HabitCompletion, DailyJournal,
    PhysicalProfile, WeightMeasurement, WorkoutSession, WorkoutExercise, WorkoutSet,
])
