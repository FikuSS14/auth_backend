# access_control/views.py
from django.http import JsonResponse
from rest_framework.decorators import api_view
from .models import Role, UserRole
from users.models import User
from auth_backend.utils.permissions import user_has_permission


@api_view(["GET"])
def list_roles(request):
    user = getattr(request, "_current_user", None)
    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    roles = Role.objects.all()
    data = [
        {
            "id": role.id,
            "name": role.name,
            "description": role.description,
            "permissions_count": role.permissions.count(),
        }
        for role in roles
    ]
    return JsonResponse({"roles": data}, safe=False, status=200)


@api_view(["POST"])
def assign_role(request):

    user = getattr(request, "_current_user", None)
    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    if not user_has_permission(user, "manage_roles"):
        return JsonResponse({"error": "Forbidden: Admins only"}, status=403)

    user_id = request.data.get("user_id")
    role_name = request.data.get("role_name")

    if not user_id or not role_name:
        return JsonResponse({"error": "user_id and role_name are required"}, status=400)

    try:
        target_user = User.objects.get(id=user_id)
        role = Role.objects.get(name=role_name)
        UserRole.objects.get_or_create(user=target_user, role=role)
        return JsonResponse(
            {"message": f"Role {role_name} assigned to user {target_user.email}"},
            status=200,
        )
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)
    except Role.DoesNotExist:
        return JsonResponse({"error": "Role not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@api_view(["DELETE"])
def remove_role(request):
    """Удалить роль у пользователя (только для admin)"""
    user = getattr(request, "_current_user", None)
    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    if not user_has_permission(user, "manage_roles"):
        return JsonResponse({"error": "Forbidden: Admins only"}, status=403)

    user_id = request.data.get("user_id")
    role_name = request.data.get("role_name")

    if not user_id or not role_name:
        return JsonResponse({"error": "user_id and role_name are required"}, status=400)

    try:
        target_user = User.objects.get(id=user_id)
        role = Role.objects.get(name=role_name)
        deleted, _ = UserRole.objects.filter(user=target_user, role=role).delete()

        if deleted > 0:
            return JsonResponse(
                {"message": f"Role {role_name} removed from {target_user.email}"},
                status=200,
            )
        else:
            return JsonResponse(
                {
                    "message": f"Role {role_name} was not assigned to {target_user.email}"
                },
                status=200,
            )
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)
    except Role.DoesNotExist:
        return JsonResponse({"error": "Role not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
