from django.urls import path

from .views import (
    ReferencePageAttachAssetAPIView,
    ReferencePageDetachAssetAPIView,
    ReferencePageInsightRetrieveAPIView,
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/insights/", ReferencePageInsightRetrieveAPIView.as_view()),
    path("<uuid:id>/attach/asset/", ReferencePageAttachAssetAPIView.as_view()),
    path("asset-detach/<uuid:id>/", ReferencePageDetachAssetAPIView.as_view()),
]
