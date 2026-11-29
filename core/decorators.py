from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def student_required(view_func):
    """Restrict view access to authenticated student accounts."""

    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if request.user.is_admin_role:
            messages.info(request, 'Redirected to the Admin Portal.')
            return redirect('dashboard:admin_home')
        return view_func(request, *args, **kwargs)

    return _wrapped


def admin_required(view_func):
    """Restrict view access to authenticated admin/staff accounts."""

    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_admin_role:
            messages.error(request, 'Access denied. Administrator privileges are required.')
            return redirect('dashboard:student_home')
        return view_func(request, *args, **kwargs)

    return _wrapped
