from django.urls import include, path

from .views import Auth0Login, VerifyEmailUserDetail, CustomVerifyEmailCustom

urlpatterns = [
    path("", include("dj_rest_auth.urls")),
    path("registration/verify-email/", CustomVerifyEmailCustom.as_view()),
    path("registration/verify-email-user/", VerifyEmailUserDetail.as_view()),
    path("registration/", include("dj_rest_auth.registration.urls")),
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
]
