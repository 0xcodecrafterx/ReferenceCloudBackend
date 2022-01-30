from django.urls import path
from .views import CustomerAssetListCreateView, AssetTypeListApiView

urlpatterns = [
    path("", CustomerAssetListCreateView.as_view()),
    path("asset-type", AssetTypeListApiView.as_view()),
]
