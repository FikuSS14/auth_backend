def user_has_permission(user, perm_name):
    from access_control.models import Permission
    from access_control.models import UserRole

    try:
        permission = Permission.objects.get(name=perm_name)
        user_roles = UserRole.objects.filter(user=user)
        role_ids = [ur.role.id for ur in user_roles]
        return permission.rolepermission_set.filter(role_id__in=role_ids).exists()
    except Permission.DoesNotExist:
        return False
