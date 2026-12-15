from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _


class SignInForm(AuthenticationForm):
    """Explain the app's sign-in rules while using Django's credential checks."""

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": _("Check your username and password. Both are case-sensitive."),
    }
