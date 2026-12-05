from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

ROLE_ORDER = ('Admin', 'Lecturer', 'Student')


def get_role(user):
    """Return 'Admin', 'Lecturer', 'Student' or None. Superusers count as Admin."""
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'Admin'
    names = set(user.groups.values_list('name', flat=True))
    for role in ROLE_ORDER:
        if role in names:
            return role
    return None


def role_required(*roles):
    """Allow the view only for users whose role is in `roles`, otherwise 403."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if get_role(request.user) not in roles:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
