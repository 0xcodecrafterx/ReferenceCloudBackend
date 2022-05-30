from django.urls import path

from .views import (
    CompanyCreateView,
    CompanyIndustryListView,
    CompanyPlanInfoView,
    CompanyRetrieveUpdateView,
    CompanySizeListView,
    CompanyListView,
    CompnayDataview

)

urlpatterns = [
    path("", CompanyCreateView.as_view()),
    path("plan/", CompanyPlanInfoView.as_view()),
    # views with static data
    path("industry/", CompanyIndustryListView.as_view()),
    path("size/", CompanySizeListView.as_view()),
    path("scaping/listdata/", CompanyListView.as_view()),
    path("scaping/data/", CompnayDataview.as_view()),
    path("<str:company_id>/", CompanyRetrieveUpdateView.as_view()),
]
