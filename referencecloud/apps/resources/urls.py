from django.urls import path

from .views import ResourceAPIView

urlpatterns = [
    path("<resource>/", ResourceAPIView.as_view()),
]
