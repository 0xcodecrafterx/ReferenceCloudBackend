from datetime import datetime
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site
from django.http import HttpResponseBadRequest
from django.utils.translation import gettext as _
from django.core.mail import send_mail
from allauth.account.models import EmailConfirmation
from allauth.account import app_settings
from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.models import EmailAddress
from allauth.account.utils import perform_login
from allauth.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.socialaccount.signals import social_account_added

from referencecloud.apps.accounts.models import User
from referencecloud.apps.core.mail import send_email


class CustomAccountAdapter(DefaultAccountAdapter):
    def get_email_confirmation_url(self, request, emailconfirmation):
        """Constructs the email confirmation (activation) url.
        Note that if you have architected your system such that email
        confirmations are sent outside of the request context `request`
        can be `None` here.
        """
        return f"{settings.DOMAIN_PROTOCOL}://{settings.DOMAIN_NAME}/registration/confirm-user/{emailconfirmation.key}/"

    def clean_email(self, email):
        """
        Validates an email value. You can hook into this if you want to
        (dynamically) restrict what email addresses can be chosen.
        """
        return email.lower()

    def send_confirmation_mail(self, request, emailconfirmation, signup):
        # # use sendgrid when in production/staging
        # if not settings.DEBUG:
        #     current_site = get_current_site(request)
        #     activate_url = self.get_email_confirmation_url(request, emailconfirmation)
        #     merge_data = {
        #         "user": emailconfirmation.email_address.user,
        #         "activate_url": activate_url,
        #         "current_site": current_site,
        #         "key": emailconfirmation.key,
        #     }
        #     # TODO: Add template ID and merge_data as needed
        #     email_template_id = ""
        #     if signup:
        #         email_template_id = ""

        #     # TODO: Move this to a celery task so that signup flow is not blocked due to
        #     # calling sendgrid API
        #     # send_email(
        #     #     recipients=[emailconfirmation.email_address.email],
        #     #     template_id=email_template_id,
        #     #     merge_global_data={},
        #     #     merge_data=merge_data,
        #     # )
        #     send_mail(f"Your account activation link is {activate_url}",
        #       settings.DEFAULT_FROM_EMAIL, [emailconfirmation.email_address.email])
        #     print(f"Your account activation link is {activate_url}")
        #     print(settings.DEFAULT_FROM_EMAI)
        #     print(emailconfirmation.email_address.email)
        # else:
        #     print("from super email")
        EmailConfirmation.objects.create(email_address=emailconfirmation.email_address, key=emailconfirmation.key, sent=datetime.now())
        super().send_confirmation_mail(request, emailconfirmation, signup)


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        # social account already exists, so this is just a login
        if sociallogin.is_existing:
            return

        # some social logins don't have an email address
        if not sociallogin.email_addresses:
            raise ImmediateHttpResponse(HttpResponseBadRequest("Email Does Not Exist"))

        # find the first verified email that we get from this sociallogin
        verified_email = None
        for email in sociallogin.email_addresses:
            if email.verified:
                verified_email = email
                break

        # no verified emails found, nothing more to do
        if not verified_email:
            raise ImmediateHttpResponse(HttpResponseBadRequest("Email not verified"))

        # checking if email address exist in our system
        try:
            existing_email = EmailAddress.objects.get(email__iexact=email.email)
        except EmailAddress.DoesNotExist as e:
            # without doing this givug error
            # allauth.socialaccount.models.SocialAccount.user.RelatedObjectDoesNotExist: SocialAccount has no user.
            sociallogin.account.user = User()
            user = sociallogin.user
            # to skip step account is_existing
            sociallogin.account.pk = 99999
            sociallogin.account.user = user
            raise e

        # if the user is not connected to a company, don't let them login
        if not existing_email.user.company:
            raise ImmediateHttpResponse(
                HttpResponseBadRequest("User not allowed to login")
            )

        sociallogin.state["process"] = "connect"
        # we don't need to verify user since its through a social login
        # the login providers that we allow must have already verified the email
        # and that's why app_settings.AppSettings.EmailVerificationMethod.NONE
        perform_login(
            request,
            existing_email.user,
            app_settings.EmailVerificationMethod.NONE,
        )

    def get_connect_redirect_url(self, request, socialaccount):
        return ""


def after_social_account_added(request, sociallogin, **kwargs):
    """
    After social account added signal to verify email explicitly
    """
    email_address = sociallogin.account.user.emailaddress_set.all()[0]
    email_address.verified = True
    email_address.primary = True
    email_address.save()


social_account_added.connect(after_social_account_added)
