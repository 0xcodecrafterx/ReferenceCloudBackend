from django.urls import path

from .views import (
    AssetTypeListView,
    CustomerAssetHistoryView,
    CustomerAssetListCreateView,
    CustomerAssetRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("", CustomerAssetListCreateView.as_view()),
    path("<uuid:id>/", CustomerAssetRetrieveUpdateDestroyAPIView.as_view()),
    path("history/", CustomerAssetHistoryView.as_view()),
    path("asset-type/", AssetTypeListView.as_view()),
]
