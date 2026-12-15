from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_safe


@sensitive_post_parameters("password1", "password2")
@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def sign_up(request):
    if request.user.is_authenticated:
        return redirect("todo_lists")

    next_url = request.POST.get("next", request.GET.get("next", ""))
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_url = ""

    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            with transaction.atomic():
                user = form.save()
        except IntegrityError:
            # A concurrent sign-up can claim the username after validation.
            username = form.cleaned_data["username"]
            user_model = get_user_model()
            if not user_model.objects.filter(username=username).exists():
                raise
            form.add_error("username", form.instance.unique_error_message(user_model, ["username"]))
        else:
            login(request, user)
            return HttpResponseRedirect(next_url or reverse("todo_lists"))

    return render(request, "registration/sign_up.html", {"form": form, "next": next_url})


@never_cache
@login_required
@require_safe
def todo_lists(request):
    return render(request, "lists.html")
