from django.urls import path

from .views import (
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
    ReferencePageShareByEmailAPIView
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/share-by-email/", ReferencePageShareByEmailAPIView.as_view()),

]
