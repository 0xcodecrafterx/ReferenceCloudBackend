from django.conf import settings
from django.urls import include, path

from dj_rest_auth.registration.views import VerifyEmailView

from .views import (
    Auth0Login,
    ConfirmInviteUserView,
    FacebookLoginView,
    GoogleLoginView,
    GoogleOauthTestView,
    InviteUserGetView,
    InviteUserView,
    LinkedinLoginView,
    Loginview,
    LogoutView,
    SocialMediaAuthView,
    TwitterLoginView,
    UserDetailByIdView,
    UserDetailView,
    UserEditView,
    UserListView,
    UserProfileEditView,
    VerifyUserView,
)

urlpatterns = [
    path("registration/", include("dj_rest_auth.registration.urls")),
    path(
        "dj-rest-auth/account-confirm-email/",
        VerifyEmailView.as_view(),
        name="account_email_verification_sent",
    ),
    path("registration/verify-user/", VerifyUserView.as_view()),
    path("login/", Loginview.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    # social login views
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
    path("facebook/", FacebookLoginView.as_view(), name="facebook_login"),
    path("google/", GoogleLoginView.as_view(), name="google_login"),
    path("linkedin/", LinkedinLoginView.as_view(), name="linkedin_login"),
    path("twitter/", TwitterLoginView.as_view(), name="twitter_login"),
    path("google/oauth/test", GoogleOauthTestView.as_view(), name="google_oauth_test"),
    path("<int:pk>/user/", UserDetailByIdView.as_view(), name="user_info_by_id_view"),
    path("user/", UserDetailView.as_view(), name="user_info_view"),
    path("profile/", UserProfileEditView.as_view(), name="user_profile"),
    path("users/", UserListView.as_view(), name="user_list_view"),
    path("user/<int:pk>/edit/", UserEditView.as_view(), name="user_edit_view"),
    path(
        "social-media/login/", SocialMediaAuthView.as_view(), name="social_media_login"
    ),
    path("invite-user/", InviteUserView.as_view(), name="invite-user"),
    path(
        "invite-user/<str:token>/", InviteUserGetView.as_view(), name="get-invite-user"
    ),
    path(
        "confirm-invite/<str:token>/",
        ConfirmInviteUserView.as_view(),
        name="get-invite-user",
    ),
    # social login views
]

if settings.DEBUG:
    urlpatterns += [
        path(
            "google/oauth/test/",
            GoogleOauthTestView.as_view(),
            name="google_oauth_test",
        ),
    ]
