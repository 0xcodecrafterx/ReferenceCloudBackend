from django.urls import path

from .views import CompanyCreateView, CompanyIndustryListView, CompanySizeListView

urlpatterns = [
    path("", CompanyCreateView.as_view()),
    path("industry/", CompanyIndustryListView.as_view()),
    path("size/", CompanySizeListView.as_view()),
]
