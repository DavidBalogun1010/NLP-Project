from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render


def role_required(role):
    """Require login and the specified portal role, allowing superusers."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped_view(request, *args, **kwargs):
            if request.user.is_superuser or request.user.role == role:
                return view_func(request, *args, **kwargs)
            return render(request, "accounts/forbidden.html", status=403)

        return wrapped_view

    return decorator