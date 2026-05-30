from rest_framework.authentication import BaseAuthentication


class JWTMiddlewareAuthentication(BaseAuthentication):
    """Передаёт пользователя, установленного JWTAuthMiddleware, в систему DRF."""

    def authenticate(self, request):
        user = getattr(request._request, 'user', None)
        if user is not None:
            return (user, None)
        return None
