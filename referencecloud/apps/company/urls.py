from django.urls import path

from .views import (
    CompanyCreateView,
    CompanyIndustryListView,
    CompanyRetrieveUpdateView,
    CompanySizeListView,
)

urlpatterns = [
    path("", CompanyCreateView.as_view()),
    path("<uuid:id>/", CompanyRetrieveUpdateView.as_view()),
    # views with static data
    path("industry/", CompanyIndustryListView.as_view()),
    path("size/", CompanySizeListView.as_view()),
]
