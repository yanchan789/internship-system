from rest_framework import permissions

from accounts.roles import get_role


class IsOwnerOrAdminOrReadOnly(permissions.BasePermission):
    """Only the student who sent the request (or an admin) can change or delete it."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.student_id == request.user.id or get_role(request.user) == 'Admin'
