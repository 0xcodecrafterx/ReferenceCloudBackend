from django.urls import include, path

from .views import (
    Auth0Login,
    ConfirmUserView,
    FacebookLoginView,
    GoogleLoginView,
    GooglOauthTestView,
    LinkedinLoginView,
    TwitterLoginView,
    VerifyUserView,
)

urlpatterns = [
    path("", include("dj_rest_auth.urls")),
    path("registration/", include("dj_rest_auth.registration.urls")),
    path("registration/confirm-user/", ConfirmUserView.as_view()),
    path("registration/verify-user/", VerifyUserView.as_view()),
    # social login views
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
    path("facebook/", FacebookLoginView.as_view(), name="facebook_login"),
    path("google/", GoogleLoginView.as_view(), name="google_login"),
    path("linkedin/", LinkedinLoginView.as_view(), name="linkedin_login"),
    path("twitter/", TwitterLoginView.as_view(), name="twitter_login"),
    path("google/oauth/test", GooglOauthTestView.as_view(), name="google_oauth_test")
    # social login views
]
