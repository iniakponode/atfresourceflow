from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from .forms import TodoItemForm
from .models import TodoItem


def _owned_item(user, list_id, item_id):
    return TodoItem.objects.filter(todo_list__owner=user, todo_list_id=list_id, pk=item_id)


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def list_detail(request, list_id):
    todo_list = get_object_or_404(request.user.todo_lists, pk=list_id)
    form = TodoItemForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        form.instance.todo_list = todo_list
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            if not request.user.todo_lists.filter(pk=list_id).exists():
                raise Http404 from None
            raise
        return redirect("list_detail", list_id=list_id)

    items = list(todo_list.items.all())
    return render(request, "todos/list_detail.html", {
        "todo_list": todo_list,
        "items": items,
        "open_item_count": sum(not item.is_completed for item in items),
        "form": form,
    })


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def edit_item(request, list_id, item_id):
    owned_item = _owned_item(request.user, list_id, item_id)
    item = get_object_or_404(owned_item)
    form = TodoItemForm(request.POST if request.method == "POST" else None, instance=item)
    if form.is_valid():
        if not owned_item.update(text=form.cleaned_data["text"]):
            raise Http404
        return redirect("list_detail", list_id=list_id)

    return render(request, "todos/form.html", {
        "form": form,
        "title": "Edit item",
        "submit_label": "Save changes",
        "cancel_url": reverse("list_detail", kwargs={"list_id": list_id}),
    })


@never_cache
@login_required
@require_POST
def update_item_status(request, list_id, item_id):
    owned_item = _owned_item(request.user, list_id, item_id)
    completed = request.POST.get("completed")
    if completed not in ("0", "1"):
        get_object_or_404(owned_item.only("pk"))
        return HttpResponseBadRequest("Choose a valid item status.")

    if not owned_item.update(is_completed=completed == "1"):
        raise Http404
    return redirect("list_detail", list_id=list_id)


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def delete_item(request, list_id, item_id):
    item = get_object_or_404(_owned_item(request.user, list_id, item_id))
    if request.method == "POST":
        item.delete()
        return redirect("list_detail", list_id=list_id)

    return render(request, "todos/item_confirm_delete.html", {"item": item})
