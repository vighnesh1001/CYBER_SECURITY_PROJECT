from rest_framework_simplejwt.authentication import JWTAuthentication
from django.conf import settings
from rest_framework.authentication import CSRFCheck
from rest_framework import exceptions

def dummy_get_response(request):
    return None

class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        header = self.get_header(request)
        
        # If the token is found in the authorization header, proceed as normal
        if header is not None:
            raw_token = self.get_raw_token(header)
        else:
            # Otherwise, check the cookies
            raw_token = request.COOKIES.get(settings.SIMPLE_JWT['AUTH_COOKIE']) or None
            
        if raw_token is None:
            return None

        from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
        try:
            validated_token = self.get_validated_token(raw_token)
            user = self.get_user(validated_token)
            
            # Enforce CSRF checking if authenticating via cookie
            if header is None:
                self.enforce_csrf(request)
                
            return user, validated_token
        except (InvalidToken, TokenError):
            return None

    def enforce_csrf(self, request):
        """
        Enforce CSRF validation for cookie based authentication.
        """
        check = CSRFCheck(dummy_get_response)
        # populates request.META['CSRF_COOKIE'], which is used in process_view()
        check.process_request(request)
        reason = check.process_view(request, None, (), {})
        if reason:
            # CSRF failed, bail with explicit error message
            raise exceptions.PermissionDenied('CSRF Failed: %s' % reason)
