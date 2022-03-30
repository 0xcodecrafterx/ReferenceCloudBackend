from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.response import Response

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .filters import ReferencePageFilter
from .models import ReferencePage
from .serializers import (
    ReferencePageCreateSerializer,
    ReferencePageDetailSerializer,
    ReferencePageListSerializer,
    ReferencePageUpdateSerializer,
)


class ReferencePageListCreateView(CompanyMixin, ListCreateAPIView):
    queryset = ReferencePage.objects.active()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReferencePageFilter
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related(
                "lead",
                "template",
            )
        )

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ReferencePageCreateSerializer
        return ReferencePageListSerializer


class ReferencePageRetrieveUpdateDestroyAPIView(
    CompanyMixin, RetrieveUpdateDestroyAPIView
):
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    permission_classes = (IsAuthenticated,)
    serializer_class = ReferencePageDetailSerializer
    queryset = ReferencePage.objects.active()
    http_method_names = ["get", "patch", "options", "delete"]

    def get_queryset(self):
        return super().get_queryset().select_related("lead")

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return ReferencePageUpdateSerializer
        return ReferencePageDetailSerializer


class ReferencePageGenerateLinkAPIView(RetrieveAPIView):
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    queryset = ReferencePage.objects.active()

    def get(self, request, *args, **kwargs):
        instance = self.get_object()
        return Response(data={"link": instance.generate_public_link()})
