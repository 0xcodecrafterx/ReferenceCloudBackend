from django.urls import include, path, re_path

from .views import Auth0Login
from dj_rest_auth.views import PasswordResetConfirmView
urlpatterns = [
    re_path('password-reset/confirm/(?P<uidb64>[0-9A-Za-z_\-]+)/(?P<token>[0-9A-Za-z]{1,13}-[0-9A-Za-z]{1,32})/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path("", include("dj_rest_auth.urls")),
    path("registration/", include("dj_rest_auth.registration.urls")),
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
]
