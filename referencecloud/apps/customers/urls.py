from django.urls import path

from .views import CustomerListCreateView, ProspectListCreateView

urlpatterns = [
    path("", CustomerListCreateView.as_view()),
    path("prospect/", ProspectListCreateView.as_view()),
]
