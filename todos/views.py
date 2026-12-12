from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .forms import TodoListForm
from .models import TodoList


@never_cache
@login_required
@require_safe
def todo_lists(request):
    return render(request, "lists.html", {"lists": request.user.todo_lists.all()})


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def create_list(request):
    form = TodoListForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        form.instance.owner = request.user
        form.save()
        return redirect("todo_lists")

    return render(request, "todos/list_form.html", {
        "form": form,
        "title": "New list",
        "submit_label": "Create list",
    })


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def rename_list(request, list_id):
    owned_list = request.user.todo_lists.filter(pk=list_id)
    todo_list = get_object_or_404(owned_list)
    form = TodoListForm(request.POST if request.method == "POST" else None, instance=todo_list)
    if form.is_valid():
        # A direct update avoids recreating a list deleted after validation.
        if not owned_list.update(name=form.cleaned_data["name"]):
            raise Http404
        return redirect("todo_lists")

    return render(request, "todos/list_form.html", {
        "form": form,
        "title": "Rename list",
        "submit_label": "Save changes",
    })


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def delete_list(request, list_id):
    todo_list = get_object_or_404(request.user.todo_lists, pk=list_id)
    if request.method == "POST":
        todo_list.delete()
        return redirect("todo_lists")

    return render(request, "todos/list_confirm_delete.html", {"todo_list": todo_list})
