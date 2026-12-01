from datetime import date

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from planner.core.models import Category

from .forms import TaskForm
from .models import Task


def task_list(request):
    today = date.today()
    overview_tasks = Task.objects.select_related("category").all()
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    priority = request.GET.get("priority", "")
    status = request.GET.get("status", "")
    tasks = Task.objects.select_related("category", "goal").all()
    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category:
        tasks = tasks.filter(category_id=category)
    if priority:
        tasks = tasks.filter(priority=priority)
    if status:
        tasks = tasks.filter(status=status)
    return render(request, "planner/tasks.html", {
        "tasks": tasks, "query": query, "category": category, "priority": priority,
        "status": status, "categories": Category.objects.all(),
        "today_tasks": overview_tasks.filter(planned_date=today),
        "upcoming_tasks": overview_tasks.filter(
            planned_date__gt=today,
            status__in=("todo", "doing"),
        ).order_by("planned_date", "priority", "created_at"),
        "overdue_tasks": overview_tasks.filter(
            planned_date__lt=today,
            status__in=("todo", "doing"),
        ).order_by("planned_date", "priority", "created_at"),
        "status_choices": Task.STATUS_CHOICES,
        "today": today,
    })


def task_create(request):
    form = TaskForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Tâche ajoutée.")
        return redirect("planner:tasks")
    return render(request, "planner/form.html", {
        "form": form, "title": "Nouvelle tâche", "back": "planner:tasks", "is_task_form": True,
    })


def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    form = TaskForm(request.POST or None, instance=task)
    if form.is_valid():
        form.save()
        messages.success(request, "Tâche mise à jour.")
        return redirect("planner:tasks")
    return render(request, "planner/form.html", {
        "form": form, "title": "Modifier la tâche", "back": "planner:tasks", "is_task_form": True,
    })


@require_POST
def task_delete(request, pk):
    get_object_or_404(Task, pk=pk).delete()
    messages.success(request, "Tâche supprimée.")
    return redirect("planner:tasks")


@require_POST
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.status = "done" if task.status != "done" else "todo"
    task.save(update_fields=["status"])
    return redirect(request.META.get("HTTP_REFERER", "planner:dashboard"))


@require_POST
def task_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    status = request.POST.get("status", "")
    valid_statuses = {choice[0] for choice in Task.STATUS_CHOICES}
    if status not in valid_statuses:
        messages.error(request, "Le statut sélectionné est invalide.")
    else:
        task.status = status
        task.save(update_fields=["status"])
    return redirect(request.META.get("HTTP_REFERER", "planner:tasks"))