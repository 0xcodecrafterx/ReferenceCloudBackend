from django.conf import settings

from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.utils import perform_login
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from referencecloud.apps.accounts.models import User


class CustomAccountAdapter(DefaultAccountAdapter):
    def get_email_confirmation_url(self, request, emailconfirmation):
        """Constructs the email confirmation (activation) url.
        Note that if you have architected your system such that email
        confirmations are sent outside of the request context `request`
        can be `None` here.
        """
        return f"{settings.DOMAIN_PROTOCOL}://{settings.DOMAIN_NAME}/{emailconfirmation.key}"


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        user = sociallogin.user
        if user.id:
            return
        try:
            customer = User.objects.get(
                email=user.email
            )  # if user exists, connect the account to the existing account and login
            sociallogin.state["process"] = "connect"
            perform_login(request, customer, EmailVerificationMethod.NONE)
        except User.DoesNotExist:
            pass

    def get_connect_redirect_url(self, request, socialaccount):
        return ""
