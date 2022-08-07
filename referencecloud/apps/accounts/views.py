from datetime import datetime
from random import choice
from string import ascii_letters, digits

from django.conf import settings
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.http import Http404
from django.shortcuts import HttpResponseRedirect, render
from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView

import allauth
from allauth.account.models import EmailAddress, EmailConfirmation
from allauth.exceptions import ImmediateHttpResponse
from allauth.socialaccount import signals
from allauth.socialaccount.adapter import get_adapter
from allauth.socialaccount.models import SocialLogin
from allauth.socialaccount.providers.base import AuthProcess
from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.linkedin_oauth2.views import LinkedInOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from allauth.socialaccount.providers.twitter.views import TwitterOAuthAdapter
from dj_rest_auth.registration.views import SocialLoginView, VerifyEmailView
from dj_rest_auth.social_serializers import TwitterLoginSerializer
from dj_rest_auth.views import LoginView, LogoutView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, serializers
from rest_framework.authtoken.models import Token
from rest_framework.filters import SearchFilter
from rest_framework.mixins import UpdateModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_204_NO_CONTENT

from referencecloud.apps.accounts.models import User
from referencecloud.apps.core.pagination import CustomPagination

# This is before import SocialLoginView for serializer which in turn calls
# https://github.com/pennersr/django-allauth/blob/0.47.0/allauth/socialaccount/helpers.py
# so this monkey patch first then import
# to money_patch complete_social_login to raise validation error instead of returning on
# line 46
from ..auth0_provider.views import Auth0OAuth2Adapter
from .filters import PermissionAndRoleWiseFilter
from .serializers import (
    ConfirmInviteUserSerializer,
    CustomVerifyEmailSerializer,
    InviteUserSerializer,
    SocialMediaAuthSerializer,
    UserDetailSerializer,
    UserEditSerializer,
    UserProfileEditSerializer,
    UserSerializer,
    VerifyEmailUserDetailSerializer,
)


def complete_social_login(request, sociallogin):
    from allauth.account.models import EmailAddress

    assert not sociallogin.is_existing
    sociallogin.lookup()
    try:
        get_adapter(request).pre_social_login(request, sociallogin)
        signals.pre_social_login.send(
            sender=SocialLogin, request=request, sociallogin=sociallogin
        )
        process = sociallogin.state.get("process")
        if process == AuthProcess.REDIRECT:
            return allauth.socialaccount.helpers._social_login_redirect(
                request, sociallogin
            )
        elif process == AuthProcess.CONNECT:
            return allauth.socialaccount.helpers._add_social_account(
                request, sociallogin
            )
        else:
            return allauth.socialaccount.helpers._complete_social_login(
                request, sociallogin
            )
    except ImmediateHttpResponse as e:
        raise serializers.ValidationError(e.response.content)
    except EmailAddress.DoesNotExist:
        return


allauth.socialaccount.helpers.complete_social_login = complete_social_login


class CustomSocialLoginView(SocialLoginView):
    def login(self):
        self.user = self.serializer.validated_data["user"]
        if self.user.id is None:
            return
        else:
            super(CustomSocialLoginView, self).login()

    def get_response(self):

        self.user = self.serializer.validated_data["user"]
        if self.user.id is None:
            serializer_class = UserDetailSerializer
            serializer = serializer_class(
                instance=self.user,
                context=self.get_serializer_context(),
            )
            response = Response(serializer.data, status=HTTP_200_OK)
            return response
        else:
            return super(CustomSocialLoginView, self).get_response()


class Auth0Login(CustomSocialLoginView):
    adapter_class = Auth0OAuth2Adapter


class FacebookLoginView(CustomSocialLoginView):
    adapter_class = FacebookOAuth2Adapter


class GoogleLoginView(CustomSocialLoginView):
    adapter_class = GoogleOAuth2Adapter
    callback_url = settings.GOOGLE_OAUTH_CALLBACK_URL
    client_class = OAuth2Client


class LinkedinLoginView(CustomSocialLoginView):
    adapter_class = LinkedInOAuth2Adapter


# This needs to


class TwitterLoginView(CustomSocialLoginView):
    serializer_class = TwitterLoginSerializer
    adapter_class = TwitterOAuthAdapter


class VerifyUserView(VerifyEmailView):
    """
    The view is used to ascertain if a user is company creator or invited user.

    In case of an invited user, we need to set their password and then confirm.
    In case of company creator, we need to confirm their email.

    The response from this API are user details with key "company_creator" to determine
    if the token belongs to the first user (company_creator) or not.

    The next step is to confirm the user using the registration/confirm-user/ endpoint.
    """

    serializer_class = VerifyEmailUserDetailSerializer

    def post(self, request, *args, **kwargs):
        self.kwargs["key"] = request.data.get("key")
        emac = self.get_object()
        if emac.email_address.verified:
            raise Http404()
        serializer = self.serializer_class(emac.email_address.user)
        return Response(serializer.data, status=HTTP_200_OK)


def confirm_user(request, key):
    confirmation = EmailConfirmation.objects.filter(key=key).first()
    if not confirmation:
        return render(
            request,
            "confirm_email.html",
            {
                "invalid": True,
                "expired": False,
            },
        )
    if confirmation.key_expired():
        return render(
            request,
            "confirm_email.html",
            {
                "invalid": False,
                "expired": True,
            },
        )
    print("User is confirmed")
    confirmation.confirm(request)
    return HttpResponseRedirect(
        settings.LOGIN_URL,
    )


class ConfirmUserView2(VerifyEmailView):
    """
    The view is used to confirm user details for both company creator or invited user.

    In case of an invited user, we need to set their password and then confirm, so
    request payload needs the key, and user password.
    In case of company creator, we just need to confirm their email, so request payload
    only needs the "key".

    The response from this API are user details with key "company_creator" to determine
    if the token belongs to the first user (company_creator) or not.

    The next step is to confirm the user using the registration/confirm-user/ endpoint.
    """

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.kwargs["key"] = serializer.validated_data["key"]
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
        return Response({"detail": _("ok")}, status=HTTP_200_OK)


class GoogleOauthTestView(TemplateView):
    template_name = "accounts/tests/google_oauth_test_template.html"


class UserListView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [
        IsAuthenticated,
    ]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = PermissionAndRoleWiseFilter
    pagination_class = CustomPagination

    def get_queryset(self):
        return User.objects.exclude(id=self.request.user.id).filter(
            company=self.request.user.company
        )


class UserEditView(generics.GenericAPIView, UpdateModelMixin):
    permission_classes = [
        IsAuthenticated,
    ]
    serializer_class = UserEditSerializer
    lookup_field = "pk"
    queryset = User.objects.all()

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)


class UserDetailByIdView(generics.RetrieveAPIView):
    permission_classes = [
        IsAuthenticated,
    ]
    serializer_class = UserSerializer
    lookup_field = "pk"
    queryset = User.objects.all()


class UserDetailView(generics.GenericAPIView):
    permission_classes = [
        IsAuthenticated,
    ]
    serializer_class = UserSerializer
    queryset = User.objects.all()

    def get(self, request, *args, **kwargs):
        instance = self.queryset.filter(id=request.user.id).first()
        serializer = UserSerializer(instance)
        return Response(serializer.data)


def user_access_token(user, context_data):
    token = Token.objects.get_or_create(user=user)
    response = {
        "access": str(token[0]),
        "user": UserSerializer(user, context=context_data).data,
    }
    return Response(response)


def check_user_and_provider_type(user, data):
    if user.provider_type == data["provider_type"]:
        return user_access_token(user, data)
    else:
        response = {"datail": f"Please continue your login using {user.provider_type}"}
        return Response(response)


class SocialMediaAuthView(generics.GenericAPIView):
    serializer_class = SocialMediaAuthSerializer

    def post(self, request, *args, **kwargs):
        serializer = SocialMediaAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer_data = serializer.validated_data
        user = User.objects.filter(email__iexact=serializer_data["email"])
        if user.exists():
            return check_user_and_provider_type(user.first(), serializer_data)
        else:
            serializer.save()
            user = User.objects.filter(
                email__iexact=serializer_data["email"],
                provider_user_id__iexact=serializer_data["provider_user_id"],
            ).first()
            data = {
                "first_name": serializer_data["first_name"],
                "email": serializer_data["email"],
                "provider_user_id": serializer_data["provider_user_id"],
                "provider_type": serializer_data["provider_type"],
            }
            return user_access_token(user, data)


class Loginview(LoginView):
    queryset = User.objects.all()

    def get_response(self):
        orginal_response = super(Loginview, self).get_response()
        instance = self.queryset.filter(email=self.request.user).first()
        serializer = UserSerializer(instance)
        orginal_response.data.update(serializer.data)
        return orginal_response


class LogoutView(LogoutView):
    pass


class UserProfileEditView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = UserProfileEditSerializer
    queryset = User.objects.all()

    def patch(self, request, *args, **kwargs):
        instance = self.queryset.filter(id=request.user.id).first()
        serializer = UserProfileEditSerializer(
            instance,
            request.data,
            context={
                "company_name": request.data.get("company_name", None),
                "company_size": request.data.get("company_size", None),
                "company_industry": request.data.get("company_industry", None),
                "company_universal_id": request.data.get("universal_id", None),
            },
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class InviteUserView(generics.CreateAPIView):
    serializer_class = InviteUserSerializer
    queryset = User.objects.all()
    permission_classes = (IsAuthenticated,)

    def post(self, request, *args, **kwargs):
        group = request.data.pop("group")
        request.data.update({"password": "example"})
        serializer = InviteUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        user = User.objects.filter(email__iexact=serializer.data.get("email")).first()
        Token.objects.get_or_create(user=user)
        admin_group = Group.objects.get(name=dict(User.UserGroups.choices).get(group))
        admin_group.user_set.add(user)
        user.company = request.user.company
        user.save()
        key = "".join(choice(ascii_letters + digits) for i in range(55))
        email_address = EmailAddress.objects.create(user=user, email=user.email)
        EmailConfirmation.objects.create(
            email_address=email_address, key=key, sent=datetime.now()
        )
        activate_url = f"{settings.INVITE_USER_URL}/{key}/"
        email_data = {
            "email_body": f"Hello from Development - ReferenceCloud ! \n You're receiving this e-mail because user has given your invitation on {settings.DOMAIN_NAME}.\n To confirm this is correct, go to \n {activate_url} \n Thank you for using Development - ReferenceCloud ! \n {settings.DOMAIN_NAME}",
            "to_email": user.email,
            "email_subject": "Invitation mail",
        }
        send_mail(
            subject=email_data["email_subject"],
            message=email_data["email_body"],
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
        return Response(
            {"detail": "Verification e-mail sent."}, status=HTTP_201_CREATED
        )


class InviteUserGetView(generics.GenericAPIView):
    serializer_class = InviteUserSerializer
    queryset = User.objects.all()

    def get(self, request, token, *args, **kwargs):
        confirmation = EmailConfirmation.objects.filter(key=token).first()
        if not confirmation:
            return Response({"error": "Link is invalid"})
        if confirmation.key_expired():
            return Response({"error": "Link is expired"})
        confirmation.confirm(request)
        user = User.objects.filter(email=confirmation.email_address).first()
        serializer = InviteUserSerializer(user)
        return Response(serializer.data, status=HTTP_200_OK)


class ConfirmInviteUserView(generics.GenericAPIView):
    queryset = User.objects.all()
    serializer_class = ConfirmInviteUserSerializer

    def patch(self, request, token, *args, **kwargs):
        confirmation = EmailConfirmation.objects.filter(key=token).first()
        user = User.objects.filter(email=confirmation.email_address).first()
        serializer = ConfirmInviteUserSerializer(user, request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return user_access_token(user=user, context_data=user)
