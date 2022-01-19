from django.urls import path

from .views import CompanyCreateView

urlpatterns = [
    path("", CompanyCreateView.as_view()),
]
