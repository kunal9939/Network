from rest_framework import permissions
from rest_framework.authentication import SessionAuthentication


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """SessionAuthentication without CSRF checks to maintain compatibility with existing JS fetch calls."""

    def enforce_csrf(self, request):
        return


class IsPostOwner(permissions.BasePermission):
    """Allow access only to the user who authored the post."""

    message = "Permission denied."

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user