from rest_framework.exceptions import PermissionDenied

def admin_only(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'admin':
            raise PermissionDenied('You do not have permission to access this resource')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# middleware.py
import jwt
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.models import AnonymousUser
from .models import CustomUser

class JWTAuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        token = request.COOKIES.get('access')  # Get access token from cookies
        if token:
            try:
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
                user = CustomUser.objects.get(id=payload['user_id'])
                request.user = user
            except jwt.ExpiredSignatureError:
                raise AuthenticationFailed("Access token expired, please login again")
            except jwt.InvalidTokenError:
                raise AuthenticationFailed("Invalid token, please login")
        else:
            request.user = AnonymousUser()
