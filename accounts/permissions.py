from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Profile


STAFF_ROLES = {
    Profile.SUPER_ADMIN,
    Profile.OWNER,
    Profile.MANAGER,
    Profile.RECEPTIONIST,
    Profile.HOUSEKEEPING,
    Profile.ACCOUNTANT,
}


def get_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return Profile.SUPER_ADMIN
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


def is_dashboard_user(user):
    return user.is_authenticated and (user.is_staff or get_role(user) in STAFF_ROLES)


def dashboard_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not is_dashboard_user(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapper


def role_required(*roles):
    def decorator(view_func):
        @dashboard_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            role = get_role(request.user)
            if request.user.is_superuser or role in roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied

        return wrapper

    return decorator
