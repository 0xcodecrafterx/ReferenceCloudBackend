from django.urls import path

from .views import (
    ReferencePageAttachAssetAPIView,
    ReferencePageDetachAssetAPIView,
    ReferencePageInsightRetrieveAPIView,
    ReferencePageInsightsAPIView,
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
    ReferencePageShareByEmailAPIView,
    TemplateListView,
    ReferencePagePublishView,
    DuplicateReferencePageCreateView
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("duplicate/<uuid:id>/", DuplicateReferencePageCreateView.as_view()),
    path("templates/", TemplateListView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/insights/", ReferencePageInsightRetrieveAPIView.as_view()),
    path("insights/", ReferencePageInsightsAPIView.as_view()),
    path("<uuid:id>/attach/asset/", ReferencePageAttachAssetAPIView.as_view()),
    path("detach/asset/", ReferencePageDetachAssetAPIView.as_view()),
    path("<uuid:id>/share/email/", ReferencePageShareByEmailAPIView.as_view()),
    path("<uuid:id>/publish/", ReferencePagePublishView.as_view()),
]
