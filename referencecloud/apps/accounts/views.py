from allauth.socialaccount.providers.auth0.views import Auth0OAuth2Adapter
from dj_rest_auth.registration.views import SocialLoginView
from rest_framework import generics
from .models import User
from .serializers import UserSerializer
from common.permissions import UserGroupPermission


class Auth0Login(SocialLoginView):
    adapter_class = Auth0OAuth2Adapter


class UserListView(generics.ListAPIView):
    """
    Example of usage of django guardian.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [UserGroupPermission]
    required_permissions = ('view_user',)