from allauth.socialaccount.providers.auth0.views import Auth0OAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView, VerifyEmailView
from dj_rest_auth.registration.serializers import RegisterSerializer

from rest_framework.response import Response
from django.http import Http404
from .serializers import VerifyEmailUserDetailSerializer, CustomVerifyEmailSerializer


class Auth0Login(SocialLoginView):
    adapter_class = Auth0OAuth2Adapter


class VerifyEmailUserDetail(VerifyEmailView):

    def get_serializer_class(self, *args, **kwargs):
        return VerifyEmailUserDetailSerializer

    def post(self, request, *args, **kwargs):
        self.kwargs['key'] = request.data.get('key')
        emac = self.get_object()
        if emac.email_address.verified:
            raise Http404()
        serializer = self.get_serializer_class()(emac.email_address.user)
        return Response(serializer.data)


class CustomVerifyEmailCustom(VerifyEmailView):

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.kwargs['key'] = serializer.validated_data['key']
        confirmation = self.get_object()
        if confirmation.email_address.verified:
            raise Http404()
        user = confirmation.email_address.user
        self.request.user = user
        # checking if not company admin then need additional details like
        # first name, last name, password
        if not user.is_company_creator:
            serializer = CustomVerifyEmailSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(self.request)
        confirmation.confirm(self.request)
        return Response({'detail': 'ok'})
