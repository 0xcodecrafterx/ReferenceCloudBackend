from django.urls import path

from .views import CustomerListCreateView, ProspectListCreateView, LinkedinScapingDataView

urlpatterns = [
    path("", CustomerListCreateView.as_view()),
    path("prospect/", ProspectListCreateView.as_view()),
    path("scraper/linkedin/", LinkedinScapingDataView.as_view())
]
