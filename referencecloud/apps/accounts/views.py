from allauth.socialaccount.providers.auth0.views import Auth0OAuth2Adapter
from dj_rest_auth.registration.views import SocialLoginView


class Auth0Login(SocialLoginView):
    adapter_class = Auth0OAuth2Adapter
