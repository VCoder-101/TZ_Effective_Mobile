from accounts.models import User
from accounts.security import decode_token


class JWTAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user = None

        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[len('Bearer '):]
            payload = decode_token(token)
            if payload:
                user_id = payload.get('user_id')
                request.user = User.objects.filter(id=user_id, is_active=True).first()

        return self.get_response(request)
