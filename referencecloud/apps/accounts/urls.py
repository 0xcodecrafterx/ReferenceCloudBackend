from django.urls import include, path

from .views import (
    Auth0Login,
    ConfirmUserView,
    FacebookLoginView,
    GoogleLoginView,
    LinkedinLoginView,
    VerifyUserView,
)

urlpatterns = [
    path("", include("dj_rest_auth.urls")),
    path("registration/", include("dj_rest_auth.registration.urls")),
    path("registration/confirm-user/", ConfirmUserView.as_view()),
    path("registration/verify-user/", VerifyUserView.as_view()),
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
    path("facebook/", FacebookLoginView.as_view(), name="auth0_login"),
    path("google/", GoogleLoginView.as_view(), name="auth0_login"),
    path("linkedin/", LinkedinLoginView.as_view(), name="auth0_login"),
    path("twitter/", LinkedinLoginView.as_view(), name="auth0_login"),
]
