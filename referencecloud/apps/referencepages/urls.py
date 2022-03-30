from django.urls import path

from .views import (
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
    ReferencePageInsightRetrieveAPIView
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/insight", ReferencePageInsightRetrieveAPIView.as_view()),

]
