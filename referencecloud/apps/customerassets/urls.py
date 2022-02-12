from django.urls import path

from .views import (
    AssetTypeListView,
    CustomerAssetListCreateView,
    CustomerAssetHistoryView,
    CustomerAssetRetrieveDestroyAPIView,
)

urlpatterns = [
    path("", CustomerAssetListCreateView.as_view()),
    path("<uuid:id>/", CustomerAssetRetrieveDestroyAPIView.as_view()),
    path("history/", CustomerAssetHistoryView.as_view()),
    path("asset-type/", AssetTypeListView.as_view()),
]
