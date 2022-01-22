
from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Permission


class UserGroupPermission(BasePermission):
    """
    Check if User has required permission or if the group has required permission
    of which he is a part of.
    """
    def has_permission(self, request, view):
        """

        """
        required_permissions = view.required_permissions
        user = request.user
        if request.user.is_anonymous:
            return False
        all_user_permissions = user.user_permissions.all()
        all_group_permission = Permission.objects.filter(group__user=user)
        return any([perm.codename in required_permissions for perm in all_user_permissions]) or \
            any([perm.codename in required_permissions for perm in all_group_permission])
