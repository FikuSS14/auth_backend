from django.http import JsonResponse
from rest_framework.decorators import api_view
from auth_backend.utils.permissions import user_has_permission


@api_view(["GET"])
def list_objects(request):
    user = getattr(request, "_current_user", None)
    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    if not user_has_permission(user, "view_objects"):
        return JsonResponse({"error": "Forbidden"}, status=403)

    mock_data = [
        {"id": 1, "name": "Report Q1", "type": "financial"},
        {"id": 2, "name": "Invoice #102", "type": "billing"},
    ]
    return JsonResponse({"objects": mock_data}, status=200)


@api_view(["PUT"])
def update_object(request, obj_id):
    user = getattr(request, "_current_user", None)
    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    if not user_has_permission(user, "edit_objects"):
        return JsonResponse({"error": "Forbidden"}, status=403)

    return JsonResponse(
        {"message": f"Object {obj_id} updated successfully", "object_id": obj_id},
        status=200,
    )
