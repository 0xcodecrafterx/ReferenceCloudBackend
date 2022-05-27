from django.urls import path

from .views import (
    AssetTypeListView,
    CustomerAssetDashboardSummaryView,
    CustomerAssetHistoryView,
    CustomerAssetInsightsView,
    CustomerAssetListCreateView,
    CustomerAssetRetrieveUpdateDestroyAPIView,
    CustomerAssetSearchView,
    CustomerAssetGlobalSearchView,
    LogoSearchApiView,
    RatingListView,
    CustomerUploadedAssetsCount,
    LogoMakeDefault, 
    AdditionLogoCreateView,
    AdditionLogoDeleteView
)

urlpatterns = [
    path("", CustomerAssetListCreateView.as_view()),
    path("insights/", CustomerAssetInsightsView.as_view()),
    path("totalcount/", CustomerUploadedAssetsCount.as_view()),
    path("summary/", CustomerAssetDashboardSummaryView.as_view()),
    path("search/", CustomerAssetSearchView.as_view()),
    path("search/global/", CustomerAssetGlobalSearchView.as_view()),
    path("<str:customerasset_id>/", CustomerAssetRetrieveUpdateDestroyAPIView.as_view()),
    path("history/", CustomerAssetHistoryView.as_view()),
    path("asset-type/", AssetTypeListView.as_view()),
    path("rating/", RatingListView.as_view()),
    path("logo/search/", LogoSearchApiView.as_view()),
    path("logo/<str:customerasset_id>/<str:logo_id>/makedefault/",LogoMakeDefault.as_view()),
    path("logo/<str:customerasset_id>/Additional/",AdditionLogoCreateView.as_view()),
    path("logo/<str:logo_id>/delete/",AdditionLogoDeleteView.as_view()),
]
