from django.urls import path

from .views import (
    DuplicateReferencePageCreateView,
    ReferencePageAttachAssetAPIView,
    ReferencePageDetachAssetAPIView,
    ReferencePageInsightRetrieveAPIView,
    ReferencePageInsightsAPIView,
    ReferencePageListCreateView,
    ReferencePagePublishView,
    ReferencePageRetrieveUpdateDestroyAPIView,
    ReferencePageShareByEmailAPIView,
    ReferencePageViewOnly,
    TemplateListView,
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path(
        "duplicate/<str:referencepage_id>/", DuplicateReferencePageCreateView.as_view()
    ),
    path("templates/", TemplateListView.as_view()),
    path("detach/asset/", ReferencePageDetachAssetAPIView.as_view()),
    path("insights/", ReferencePageInsightsAPIView.as_view()),
    path(
        "<str:referencepage_id>/attach/asset/",
        ReferencePageAttachAssetAPIView.as_view(),
    ),
    path(
        "<str:referencepage_id>/insights/",
        ReferencePageInsightRetrieveAPIView.as_view(),
    ),
    path(
        "<str:referencepage_id>/share/email/",
        ReferencePageShareByEmailAPIView.as_view(),
    ),
    path("<str:referencepage_id>/publish/", ReferencePagePublishView.as_view()),
    path(
        "<str:referencepage_id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()
    ),
    path("<str:referencepage_id>/view/", ReferencePageViewOnly.as_view()),
]
