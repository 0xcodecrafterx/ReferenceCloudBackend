from django.urls import path

from .views import RatingListView, LogoSearchApiView

urlpatterns = [
    path("rating/", RatingListView.as_view()),
    path("logosearch/", LogoSearchApiView.as_view()),
]
