from allauth.account.models import EmailAddress
from allauth.socialaccount.adapter import get_adapter
from allauth.socialaccount.providers.auth0.provider import Auth0Provider


class Auth0CustomEmailVerificationProvider(Auth0Provider):
    id = "auth0_custom_email_verify"
    name = "Auth0_Custom_Email_Verify"

    def extract_email_addresses(self, data):
        ret = []
        email = data.get("email")
        if email and data.get("email_verified"):
            ret.append(EmailAddress(email=email, verified=True, primary=True))
        return ret


provider_classes = [Auth0CustomEmailVerificationProvider]
