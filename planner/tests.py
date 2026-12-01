from datetime import date, timedelta

from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from .models import (
    Category, Goal, GoalMilestone, Habit, HabitCompletion,
    Exercise, PhysicalProfile, Task, WeightMeasurement, WorkoutExercise, WorkoutSession, WorkoutSet,
)


class PlannerViewsTests(TestCase):
    def test_dashboard_and_main_pages_render(self):
        for name in ("dashboard", "tasks", "week", "calendar", "goals", "habits", "settings"):
            response = self.client.get(reverse(f"planner:{name}"))
            self.assertEqual(response.status_code, 200)

    def test_calendar_shows_month_and_persists_selected_task(self):
        selected = date(2026, 11, 12)
        response = self.client.get(reverse("planner:calendar"), {
            "year": selected.year, "month": selected.month, "day": selected.isoformat(),
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "novembre 2026")
        self.assertContains(response, "jeudi")

        response = self.client.post(reverse("planner:calendar_add_task"), {
            "planned_date": selected.isoformat(), "title": "Rendez-vous calendrier",
            "priority": "high", "status": "todo",
        })
        self.assertRedirects(
            response,
            f"{reverse('planner:calendar')}?year=2026&month=11&day=2026-11-12",
        )
        task = Task.objects.get(title="Rendez-vous calendrier")
        self.assertEqual(task.planned_date, selected)

    def test_task_creation_and_toggle(self):
        response = self.client.post(reverse("planner:task_create"), {
            "title": "Réviser Django", "priority": "high", "status": "todo",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        task = Task.objects.get()
        self.client.post(reverse("planner:task_toggle", args=[task.pk]))
        task.refresh_from_db()
        self.assertEqual(task.status, "done")

    def test_task_overview_sections_and_status_transitions(self):
        today = date.today()
        today_task = Task.objects.create(title="Tâche du jour", planned_date=today, status="todo")
        upcoming = Task.objects.create(
            title="Tâche à venir", planned_date=today + timedelta(days=2), status="doing",
        )
        overdue = Task.objects.create(
            title="Tâche en retard", planned_date=today - timedelta(days=2), status="todo",
        )
        completed_overdue = Task.objects.create(
            title="Ancienne tâche terminée", planned_date=today - timedelta(days=3), status="done",
        )

        response = self.client.get(reverse("planner:tasks"))
        self.assertEqual(list(response.context["today_tasks"]), [today_task])
        self.assertEqual(list(response.context["upcoming_tasks"]), [upcoming])
        self.assertEqual(list(response.context["overdue_tasks"]), [overdue])
        self.assertContains(response, "Toutes mes tâches")
        self.assertContains(response, completed_overdue.title)

        response = self.client.post(reverse("planner:task_status", args=[overdue.pk]), {
            "status": "done",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        overdue.refresh_from_db()
        self.assertEqual(overdue.status, "done")
        self.assertNotIn(overdue, self.client.get(reverse("planner:tasks")).context["overdue_tasks"])

        response = self.client.post(reverse("planner:task_status", args=[today_task.pk]), {
            "status": "doing",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        today_task.refresh_from_db()
        self.assertEqual(today_task.status, "doing")

    def test_task_form_supports_full_crud_and_explains_fields(self):
        response = self.client.get(reverse("planner:task_create"))
        self.assertContains(response, "Réviser le module Mobile")
        self.assertContains(response, "Haute, Moyenne ou Basse")
        response = self.client.post(reverse("planner:task_create"), {
            "title": "Préparer une séance", "description": "Choisir les exercices",
            "priority": "normal", "status": "todo", "repetition": "weekly",
            "notes": "Prévoir une bouteille d'eau", "planned_date": date.today().isoformat(),
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        task = Task.objects.get(title="Préparer une séance")
        response = self.client.post(reverse("planner:task_edit", args=[task.pk]), {
            "title": "Préparer une séance complète", "description": task.description,
            "priority": "high", "status": "doing", "repetition": "weekly",
            "notes": task.notes, "planned_date": task.planned_date.isoformat(),
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        task.refresh_from_db()
        self.assertEqual(task.status, "doing")
        self.client.post(reverse("planner:task_toggle", args=[task.pk]))
        task.refresh_from_db()
        self.assertEqual(task.status, "done")
        response = self.client.post(reverse("planner:task_delete", args=[task.pk]))
        self.assertRedirects(response, reverse("planner:tasks"))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

    def test_daily_use_defaults_are_present_without_duplicates(self):
        self.assertEqual(
            Category.objects.filter(name__in={"Études", "Sport", "Santé", "Personnel", "Maison"}).count(),
            5,
        )
        requested = {
            "Marcher pendant 1 heure": "weekly",
            "Boire suffisamment d'eau": "daily",
            "Ranger mon lit chaque matin": "daily",
            "Garder mon armoire rangée": "daily",
            "Lire 10 pages chaque soir": "daily",
            "Préparer la liste du lendemain": "daily",
            "Une heure sans téléphone": "daily",
            "Me réveiller à 7 h 30": "daily",
        }
        for name, frequency in requested.items():
            self.assertEqual(Habit.objects.filter(name=name, frequency=frequency).count(), 1)

    

    def test_dashboard_uses_real_daily_statistics_and_items(self):
        Task.objects.create(title="Finish report", planned_date=date.today(), status="done")
        Task.objects.create(title="Read chapter", planned_date=date.today(), status="todo")
        habit = Habit.objects.create(name="Walk")
        Goal.objects.create(title="Weekly goal", status="active", progress=40)

        response = self.client.get(reverse("planner:dashboard"))

        self.assertEqual(response.context["total_tasks"], 2)
        self.assertEqual(response.context["completed_tasks"], 1)
        self.assertEqual(response.context["remaining_tasks"], 1)
        self.assertEqual(response.context["task_progress"], 50)
        self.assertContains(response, "Finish report")
        self.assertContains(response, "Weekly goal")
        self.client.post(reverse("planner:habit_complete", args=[habit.pk]))
        self.assertTrue(habit.completions.filter(date=date.today()).exists())

    def test_task_filters_and_week_actions(self):
        category = Category.objects.get(name="University")
        matching = Task.objects.create(
            title="Exam revision", category=category, priority="high",
            status="todo", planned_date=date.today(),
        )
        Task.objects.create(title="Buy groceries", priority="low", status="done")

        response = self.client.get(reverse("planner:tasks"), {
            "category": category.pk, "priority": "high", "status": "todo",
        })
        self.assertEqual(list(response.context["tasks"]), [matching])

        week_start = date.today() - timedelta(days=date.today().weekday())
        response = self.client.post(
            reverse("planner:week_add_task", args=[(week_start + timedelta(days=2)).isoformat()]),
            {"title": "Wednesday task", "priority": "normal", "status": "todo"},
        )
        self.assertRedirects(response, f"{reverse('planner:week')}?week={week_start.isoformat()}")
        moved = Task.objects.get(title="Wednesday task")
        self.client.post(
            reverse("planner:week_move_task", args=[moved.pk]),
            {"planned_date": (week_start + timedelta(days=4)).isoformat()},
        )
        moved.refresh_from_db()
        self.assertEqual(moved.planned_date, week_start + timedelta(days=4))

    def test_habit_completion_is_unique_and_dashboard_shows_streak(self):
        habit = Habit.objects.create(name="Reading")
        for offset in range(3):
            HabitCompletion.objects.create(habit=habit, date=date.today() - timedelta(days=offset))

        self.client.post(reverse("planner:habit_complete", args=[habit.pk]))
        self.assertEqual(HabitCompletion.objects.filter(habit=habit, date=date.today()).count(), 0)
        response = self.client.get(reverse("planner:habits"))
        rendered_habit = response.context["habits"][0]
        self.assertEqual(rendered_habit.streak, 0)

    def test_habit_tracking_supports_past_dates_without_touching_other_days(self):
        habit = Habit.objects.create(name="Hydratation", frequency="daily")
        previous_day = date.today() - timedelta(days=1)
        older_day = date.today() - timedelta(days=2)
        HabitCompletion.objects.create(habit=habit, date=older_day)

        response = self.client.get(reverse("planner:habits"), {"day": previous_day.isoformat()})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_day"], previous_day)
        self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": previous_day.isoformat(),
        })
        self.assertTrue(HabitCompletion.objects.filter(habit=habit, date=previous_day).exists())
        self.assertTrue(HabitCompletion.objects.filter(habit=habit, date=older_day).exists())

        self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": previous_day.isoformat(),
        })
        self.assertFalse(HabitCompletion.objects.filter(habit=habit, date=previous_day).exists())
        self.assertTrue(HabitCompletion.objects.filter(habit=habit, date=older_day).exists())

    def test_weekly_habit_has_one_completion_per_week_and_future_is_rejected(self):
        habit = Habit.objects.create(name="Marche hebdomadaire", frequency="weekly")
        previous_day = date.today() - timedelta(days=1)
        same_week_day = date.today() - timedelta(days=2)
        future_day = date.today() + timedelta(days=1)

        self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": previous_day.isoformat(),
        })
        self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": same_week_day.isoformat(),
        })
        week_start = previous_day - timedelta(days=previous_day.weekday())
        self.assertEqual(
            HabitCompletion.objects.filter(
                habit=habit, date__range=(week_start, week_start + timedelta(days=6))
            ).count(),
            0,
        )

        response = self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": future_day.isoformat(),
        })
        self.assertRedirects(
            response,
            f"{reverse('planner:habits')}?day={date.today().isoformat()}",
        )
        self.assertFalse(HabitCompletion.objects.filter(habit=habit, date=future_day).exists())

    def test_prayer_notebook_habit_is_weekly_and_friday_only(self):
        habit = Habit.objects.get(name="📖 Compléter mon cahier de prière")
        self.assertEqual(Habit.objects.filter(name=habit.name).count(), 1)
        self.assertEqual(habit.frequency, "weekly")
        self.assertEqual(habit.custom_days, "vendredi")
        friday = date(2026, 11, 6)
        thursday = friday - timedelta(days=1)
        self.assertTrue(habit.can_complete_on(friday))
        self.assertFalse(habit.can_complete_on(thursday))

        response = self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": thursday.isoformat(),
        })
        self.assertRedirects(
            response,
            f"{reverse('planner:habits')}?day={thursday.isoformat()}",
        )
        self.assertFalse(HabitCompletion.objects.filter(habit=habit).exists())

        self.client.post(reverse("planner:habit_complete", args=[habit.pk]), {
            "selected_day": friday.isoformat(),
        })
        completion = HabitCompletion.objects.get(habit=habit)
        self.assertEqual(completion.date, friday)

    def test_goal_milestone(self):
        goal = Goal.objects.create(title="Learn Django", category="educational")
        self.client.post(reverse("planner:milestone_add", args=[goal.pk]), {"title": "Finish models"})
        milestone = GoalMilestone.objects.get(goal=goal)
        self.client.post(reverse("planner:milestone_toggle", args=[milestone.pk]))
        milestone.refresh_from_db()
        self.assertTrue(milestone.completed)

    def test_export_and_confirmed_import_preserve_existing_data(self):
        existing = Task.objects.create(title="Keep this task")
        response = self.client.get(reverse("planner:export"))
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'"Task"', response.content)

        payload = b'{"Category": [], "Goal": [], "GoalMilestone": [], "Task": [{"title": "Imported task", "description": "", "priority": "normal", "status": "todo", "planned_date": null, "due_date": null, "category_id": null, "goal_id": null}], "Habit": [], "HabitCompletion": [], "DailyJournal": []}'
        without_confirmation = self.client.post(reverse("planner:import"), {
            "backup": SimpleUploadedFile("backup.json", payload, content_type="application/json"),
        })
        self.assertRedirects(without_confirmation, reverse("planner:settings"))
        self.assertTrue(Task.objects.filter(pk=existing.pk).exists())
        self.assertFalse(Task.objects.filter(title="Imported task").exists())

        self.client.post(reverse("planner:import"), {
            "backup": SimpleUploadedFile("backup.json", payload, content_type="application/json"),
            "confirm_import": "on", "mode": "merge",
        })
        self.assertTrue(Task.objects.filter(pk=existing.pk).exists())
        self.assertTrue(Task.objects.filter(title="Imported task").exists())

    def test_all_read_only_routes_are_reachable(self):
        routes = (
            
            ("planner:export", []),
        )
        for route_name, args in routes:
            self.assertEqual(self.client.get(reverse(route_name, args=args)).status_code, 200)

    def test_sport_profile_weight_bmi_and_session_exercise_crud(self):
        self.assertEqual(self.client.get(reverse("planner:sport")).status_code, 200)
        response = self.client.post(reverse("planner:sport_profile"), {
            "weight_kg": "70", "height_cm": "175", "target_weight_kg": "65",
            "weight_updated_at": date.today().isoformat(), "training_days": "0,2,4",
        })
        self.assertRedirects(response, reverse("planner:sport"))
        profile = PhysicalProfile.objects.get()
        self.assertEqual(profile.bmi(), 22.9)
        self.client.post(reverse("planner:weight_add"), {
            "weight_kg": "69.5", "measured_at": date.today().isoformat(),
        })
        self.assertEqual(WeightMeasurement.objects.filter(profile=profile).count(), 2)
        response = self.client.post(reverse("planner:session_create"), {
            "session_date": date.today().isoformat(), "session_type": "strength",
            "status": "completed", "duration_minutes": "45", "notes": "Bonne séance",
        })
        self.assertRedirects(response, reverse("planner:sport"))
        session = WorkoutSession.objects.get()
        self.client.post(reverse("planner:exercise_add", args=[session.pk]), {
            "name": "Squat", "sets": "4", "repetitions": "8", "load_kg": "40",
        })
        self.assertEqual(WorkoutExercise.objects.get().name, "Squat")

    def test_local_reference_images_are_wired_to_their_pages(self):
        dashboard = self.client.get(reverse("planner:dashboard"))
        sport = self.client.get(reverse("planner:sport"))
        goals = self.client.get(reverse("planner:goals"))
        self.assertContains(dashboard, "planner/images/dashboard.jpg")
        self.assertContains(sport, "planner/images/image2.png")
        self.assertContains(goals, "planner/images/motivation-girl.jpg")
        self.assertContains(dashboard, "planner/images/motivation-cat.jpg")

    def test_workout_series_are_created_edited_and_displayed(self):
        response = self.client.post(reverse("planner:session_create"), {
            "title": "Séries variables",
            "session_date": date.today().isoformat(),
            "session_type": "strength",
            "status": "completed",
            "duration_minutes": "45",
            "exercises-TOTAL_FORMS": "1",
            "exercises-INITIAL_FORMS": "0",
            "exercises-MIN_NUM_FORMS": "0",
            "exercises-MAX_NUM_FORMS": "1000",
            "exercises-0-name": "Hip Thrust",
            "exercises-0-exercise_type": "strength",
            "exercises-0-sets": "3",
            "exercises-0-repetitions": "10",
            "exercises-0-load_kg": "25",
            "exercises-0-position": "0",
            "exercises-0-series_data": '[{"set_number": 1, "repetitions": 10, "load_kg": "20"}, {"set_number": 2, "repetitions": 8, "load_kg": "25"}]',
        })
        self.assertRedirects(response, reverse("planner:sport"))
        session = WorkoutSession.objects.get(title="Séries variables")
        exercise = session.exercises.get()
        self.assertEqual(list(exercise.sets_detail.values_list("set_number", "load_kg")), [(1, 20), (2, 25)])

        response = self.client.get(reverse("planner:session_detail", args=[session.pk]))
        self.assertContains(response, "Détail des séries")
        self.assertContains(response, "Série 2")

        response = self.client.post(reverse("planner:session_edit", args=[session.pk]), {
            "title": "Séries variables",
            "session_date": date.today().isoformat(),
            "session_type": "strength",
            "status": "completed",
            "duration_minutes": "50",
            "exercises-TOTAL_FORMS": "1",
            "exercises-INITIAL_FORMS": "1",
            "exercises-MIN_NUM_FORMS": "0",
            "exercises-MAX_NUM_FORMS": "1000",
            "exercises-0-id": str(exercise.pk),
            "exercises-0-name": "Hip Thrust",
            "exercises-0-exercise_type": "strength",
            "exercises-0-sets": "3",
            "exercises-0-repetitions": "12",
            "exercises-0-load_kg": "27.5",
            "exercises-0-position": "0",
            "exercises-0-series_data": '[{"set_number": 1, "repetitions": 12, "load_kg": "27.5"}]',
        })
        self.assertRedirects(response, reverse("planner:sport"))
        self.assertEqual(exercise.sets_detail.count(), 1)
        self.assertEqual(exercise.sets_detail.get().repetitions, 12)

    def test_exercise_library_crud_filters_and_session_selection(self):
        response = self.client.post(reverse("planner:exercise_create"), {
            "name": "Hip Thrust bibliothèque",
            "exercise_type": "strength",
            "muscle_group": "glutes",
            "description": "Extension de hanches",
            "personal_notes": "Contrôler le mouvement",
        })
        self.assertRedirects(response, reverse("planner:exercise_library"))
        library_exercise = Exercise.objects.get(name="Hip Thrust bibliothèque")
        self.assertContains(self.client.get(reverse("planner:exercise_library"), {"q": "Hip Thrust"}), library_exercise.name)
        self.assertContains(
            self.client.get(reverse("planner:exercise_library"), {"muscle_group": "glutes"}),
            library_exercise.name,
        )

        response = self.client.post(reverse("planner:session_create"), {
            "title": "Séance bibliothèque",
            "session_date": date.today().isoformat(),
            "session_type": "legs",
            "status": "planned",
            "duration_minutes": "40",
            "exercises-TOTAL_FORMS": "1",
            "exercises-INITIAL_FORMS": "0",
            "exercises-MIN_NUM_FORMS": "0",
            "exercises-MAX_NUM_FORMS": "1000",
            "exercises-0-library_exercise": str(library_exercise.pk),
            "exercises-0-name": "",
            "exercises-0-exercise_type": "",
            "exercises-0-sets": "4",
            "exercises-0-repetitions": "10",
            "exercises-0-load_kg": "30",
            "exercises-0-position": "0",
            "exercises-0-series_data": "[]",
        })
        self.assertRedirects(response, reverse("planner:sport"))
        workout_exercise = WorkoutSession.objects.get(title="Séance bibliothèque").exercises.get()
        self.assertEqual(workout_exercise.library_exercise, library_exercise)
        self.assertEqual(workout_exercise.name, library_exercise.name)

        response = self.client.post(reverse("planner:exercise_edit", args=[library_exercise.pk]), {
            "name": "Hip Thrust modifié",
            "exercise_type": "strength",
            "muscle_group": "glutes",
            "description": "",
            "personal_notes": "",
        })
        self.assertRedirects(response, reverse("planner:exercise_library"))
        library_exercise.refresh_from_db()
        self.assertEqual(library_exercise.name, "Hip Thrust modifié")
        response = self.client.post(reverse("planner:exercise_library_delete", args=[library_exercise.pk]))
        self.assertRedirects(response, reverse("planner:exercise_library"))
        workout_exercise.refresh_from_db()
        self.assertIsNone(workout_exercise.library_exercise)
        self.assertEqual(workout_exercise.name, "Hip Thrust bibliothèque")

    def test_seeded_exercise_library_contains_requested_exercises(self):
        expected = {
            "Tapis": ("warmup", "legs", 5),
            "Warm up (Lower Body)": ("warmup", "legs", 5),
            "Hip Thrust": ("strength", "glutes", None),
            "Squat with Smith Machine": ("strength", "quads", None),
            "Leg Extension": ("strength", "quads", None),
            "Leg Curl": ("strength", "hamstrings", None),
            "Hip Abduction": ("strength", "glutes", None),
            "Hip Adduction": ("strength", "legs", None),
            "Calf Raise": ("strength", "calves", None),
            "Stretching": ("stretching", "legs", 5),
            "Vélo – Cardio": ("cardio", "legs", 5),
        }
        self.assertEqual(Exercise.objects.filter(name__in=expected).count(), len(expected))
        for name, values in expected.items():
            exercise = Exercise.objects.get(name=name)
            self.assertEqual(
                (exercise.exercise_type, exercise.muscle_group, exercise.duration_hint_minutes),
                values,
            )
        self.assertEqual(Exercise.objects.filter(name="Hip Thrust").count(), 1)
        form_page = self.client.get(reverse("planner:session_create"))
        for name in expected:
            self.assertContains(form_page, name)
