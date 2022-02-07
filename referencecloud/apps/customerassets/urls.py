from django.urls import path

from .views import (
    AssetTypeListView,
    CustomerAssetCreateView,
    CustomerAssetHistoryView,
    CustomerAssetRetrieveDestroyAPIView,
)

urlpatterns = [
    path("", CustomerAssetCreateView.as_view()),
    path("<uuid:id>/", CustomerAssetRetrieveDestroyAPIView.as_view()),
    path("history/", CustomerAssetHistoryView.as_view()),
    path("asset-type/", AssetTypeListView.as_view()),
]
