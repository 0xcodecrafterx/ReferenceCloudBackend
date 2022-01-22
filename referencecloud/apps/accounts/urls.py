from django.urls import include, path

from .views import Auth0Login, UserListView

urlpatterns = [
    path("", include("allauth.urls")),
    path("registration/", include("dj_rest_auth.registration.urls")),
    path("auth0/", Auth0Login.as_view(), name="auth0_login"),
    path("users/", UserListView.as_view(), name="test-permission")
]
