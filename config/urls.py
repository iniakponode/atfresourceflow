from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import RedirectView

from . import views
from .forms import SignInForm


urlpatterns = [
    path("", RedirectView.as_view(pattern_name="todo_lists"), name="home"),
    path("accounts/sign-up/", views.sign_up, name="sign_up"),
    path("accounts/sign-in/", LoginView.as_view(authentication_form=SignInForm), name="sign_in"),
    path("accounts/sign-out/", LogoutView.as_view(), name="sign_out"),
    path("lists/", views.todo_lists, name="todo_lists"),
]
