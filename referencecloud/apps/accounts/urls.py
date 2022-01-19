from django.urls import include, path

from .views import Auth0Login

urlpatterns = [
    path("", include("dj_rest_auth.urls")),
    path("registration/", include("dj_rest_auth.registration.urls")),
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
]
