from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import GoalForm, MilestoneForm
from .models import Goal, GoalMilestone


def _update_goal_progress(goal):
    """Si l'objectif a des étapes, la progression = % d'étapes validées."""
    total = goal.milestones.count()
    if total:
        done = goal.milestones.filter(completed=True).count()
        goal.progress = round(done / total * 100)
        goal.save(update_fields=["progress"])


def goals(request):
    goals_list = list(Goal.objects.prefetch_related("milestones").all())
    for goal in goals_list:
        milestones = list(goal.milestones.all())
        goal.milestones_total = len(milestones)
        goal.milestones_done = sum(1 for m in milestones if m.completed)
    return render(request, "planner/goals.html", {
        "goals": goals_list,
        "active_goals": [g for g in goals_list if g.status == "active"],
        "completed_goals": [g for g in goals_list if g.status == "completed"],
    })


def goal_create(request):
    form = GoalForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Objectif créé.")
        return redirect("planner:goals")
    return render(request, "planner/form.html", {"form": form, "title": "Nouvel objectif", "back": "planner:goals"})


def goal_edit(request, pk):
    goal = get_object_or_404(Goal, pk=pk)
    form = GoalForm(request.POST or None, instance=goal)
    if form.is_valid():
        form.save()
        messages.success(request, "Objectif mis à jour.")
        return redirect("planner:goals")
    return render(request, "planner/form.html", {"form": form, "title": "Modifier l'objectif", "back": "planner:goals"})


@require_POST
def goal_delete(request, pk):
    get_object_or_404(Goal, pk=pk).delete()
    messages.success(request, "Objectif supprimé.")
    return redirect("planner:goals")


@require_POST
def milestone_add(request, pk):
    goal = get_object_or_404(Goal, pk=pk)
    form = MilestoneForm(request.POST)
    if form.is_valid():
        milestone = form.save(commit=False)
        milestone.goal = goal
        milestone.save()
        _update_goal_progress(goal)
        messages.success(request, "Étape ajoutée.")
    else:
        messages.error(request, "Étape invalide.")
    return redirect("planner:goals")


@require_POST
def milestone_toggle(request, pk):
    milestone = get_object_or_404(GoalMilestone, pk=pk)
    milestone.completed = not milestone.completed
    milestone.save(update_fields=["completed"])
    _update_goal_progress(milestone.goal)
    return redirect("planner:goals")