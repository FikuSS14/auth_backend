from django.http import JsonResponse
from rest_framework.decorators import api_view
from .models import User
from .serializers import RegisterSerializer, UserSerializer
from auth_backend.utils.jwt import generate_jwt
from django.contrib.auth.hashers import (
    check_password,
)
import hashlib


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()


@api_view(["POST"])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return JsonResponse({"message": "User created successfully"}, status=201)
    return JsonResponse(serializer.errors, status=400)


@api_view(["POST"])
def login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({"error": "Invalid credentials"}, status=401)

    if not user.is_active:
        return JsonResponse({"error": "Account deactivated"}, status=403)

    salt, stored_hash = user.password_hash.split(":")
    pwd_hash = hash_password(password, salt)
    if pwd_hash == stored_hash:
        token = generate_jwt(user)
        return JsonResponse({"token": token}, status=200)
    return JsonResponse({"error": "Invalid credentials"}, status=401)


@api_view(["POST"])
def logout(request):

    return JsonResponse({"message": "Logged out"}, status=200)


@api_view(["GET", "PUT"])
def profile(request):
    user = getattr(request, "_current_user", None)
    if not user:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    if request.method == "GET":
        serializer = UserSerializer(user)
        return JsonResponse(serializer.data)

    elif request.method == "PUT":
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=400)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@api_view(["DELETE"])
def delete_account(request):
    user = request.user
    user.is_active = False
    user.save()
    return JsonResponse({"message": "Account deactivated"}, status=200)
