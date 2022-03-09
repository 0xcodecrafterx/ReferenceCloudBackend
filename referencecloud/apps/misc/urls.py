from django.urls import path

from .views import RatingListView, LogoSearchApiView

urlpatterns = [
    path("rating/", RatingListView.as_view()),
    path("logo/search", LogoSearchApiView.as_view()),
]
