# -*- coding: utf-8 -*-
import requests
from allauth.socialaccount.providers.auth0.views import (
    Auth0OAuth2Adapter as BaseAuth0OAuth2Adapter,
)
from allauth.socialaccount.providers.oauth2.views import (
    OAuth2CallbackView,
    OAuth2LoginView,
)

from referencecloud.apps.auth0_provider.provider import (
    Auth0CustomEmailVerificationProvider,
)


class Auth0OAuth2Adapter(BaseAuth0OAuth2Adapter):
    provider_id = Auth0CustomEmailVerificationProvider.id

    def complete_login(self, request, app, token, response):
        """
        Method is overriden to include email_verified in the provider data.
        :param request:
        :param app:
        :param token:
        :param response:
        :return:
        """
        extra_data = requests.get(
            self.profile_url, params={"access_token": token.token}
        )

        extra_data = extra_data.json()
        extra_data = {
            "user_id": extra_data["sub"],
            "id": extra_data["sub"],
            "name": extra_data["name"],
            "email": extra_data["email"],
            "email_verified": extra_data["email_verified"],
        }

        return self.get_provider().sociallogin_from_response(request, extra_data)


oauth2_login = OAuth2LoginView.adapter_view(Auth0OAuth2Adapter)
oauth2_callback = OAuth2CallbackView.adapter_view(Auth0OAuth2Adapter)
