from django.http import JsonResponse
from auth_backend.utils.jwt import decode_jwt
from users.models import User


class AuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print("\n" + "=" * 60)
        print("🔹 AUTH MIDDLEWARE: НАЧАЛО ОБРАБОТКИ ЗАПРОСА")
        print(f"Запрашиваемый путь: {request.path}")
        print(f"Метод: {request.method}")

        auth_header = request.META.get("HTTP_AUTHORIZATION")
        print(f"Заголовок HTTP_AUTHORIZATION: {auth_header}")

        # Список путей без аутентификации
        excluded_paths = ["/api/auth/register/", "/api/auth/login/"]
        if request.path in excluded_paths:
            print("Путь в списке исключений — пропускаем аутентификацию")
            return self.get_response(request)

        if not auth_header:
            print("Заголовок Authorization отсутствует")
            return JsonResponse({"error": "Authorization header missing"}, status=401)

        if not auth_header.startswith("Bearer "):
            print(f"Неверный формат заголовка: {auth_header}")
            return JsonResponse(
                {"error": "Authorization must start with Bearer"}, status=401
            )

        token = auth_header.split(" ")[1]
        print(f"Извлечён токен (первые 20 символов): {token[:20]}...")

        try:
            payload = decode_jwt(token)
            print(f"Токен расшифрован: {payload}")

            user = User.objects.get(id=payload["user_id"], is_active=True)
            request._current_user = user
            print(
                f"ПОЛЬЗОВАТЕЛЬ АВТОРИЗОВАН: {user.email} ({user.first_name} {user.last_name})"
            )
        except User.DoesNotExist:
            print("Пользователь не найден или неактивен")
            return JsonResponse({"error": "User not found or deactivated"}, status=401)
        except Exception as e:
            print(f"Ошибка при декодировании токена: {type(e).__name__}: {e}")
            return JsonResponse({"error": "Invalid or expired token"}, status=401)

        print("Передаём запрос дальше")
        print("=" * 60 + "\n")

        return self.get_response(request)
