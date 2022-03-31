from django.urls import path

from .views import (
    ReferencePageAttachAssetAPIView,
    ReferencePageDetachAssetAPIView,
    ReferencePageInsightRetrieveAPIView,
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
    ReferencePageShareByEmailAPIView,
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/insights/", ReferencePageInsightRetrieveAPIView.as_view()),
    path("<uuid:id>/attach/asset/", ReferencePageAttachAssetAPIView.as_view()),
    path("asset-detach/", ReferencePageDetachAssetAPIView.as_view()),
    path("<uuid:id>/share-by-email/", ReferencePageShareByEmailAPIView.as_view()),
]
