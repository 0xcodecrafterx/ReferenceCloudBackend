from django.urls import path

from .views import ReferencePageListCreateView, ReferencePageRetrieveUpdateAPIView

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateAPIView.as_view()),
]
