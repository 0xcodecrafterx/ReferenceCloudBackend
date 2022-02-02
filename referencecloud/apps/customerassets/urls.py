from django.urls import path
from .views import CustomerAssetCreateView, AssetTypeListApiView, CustomerAssetHistoryView

urlpatterns = [
    path("", CustomerAssetCreateView.as_view()),
    path("history", CustomerAssetHistoryView.as_view()),
    path("asset-type", AssetTypeListApiView.as_view()),
]
