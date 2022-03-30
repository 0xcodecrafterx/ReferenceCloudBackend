from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.response import Response
from rest_framework.status import HTTP_204_NO_CONTENT

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .filters import ReferencePageFilter
from .models import ReferencePage
from .serializers import (
    ReferencePageCreateSerializer,
    ReferencePageCustomerAssetAttachSerializer,
    ReferencePageCustomerAssetDetachSerializer,
    ReferencePageDetailSerializer,
    ReferencePageInsightDetailSerializer,
    ReferencePageListSerializer,
    ReferencePageUpdateSerializer,
)
from .signals import asset_attach_detach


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


class ReferencePageInsightRetrieveAPIView(CompanyMixin, RetrieveAPIView):
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    serializer_class = ReferencePageInsightDetailSerializer
    queryset = ReferencePage.objects.active().select_related("insights")


# Public API view
# TODO: Change serializer as needed later, since we don't want any info leak
class ReferencePageRetrieveAPIView(RetrieveAPIView):
    """
    This is used to get the public information to view for the reference page.

    Increments the page view count everytime a page is accessed.
    """

    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    serializer_class = ReferencePageDetailSerializer
    queryset = ReferencePage.objects.active()
    http_method_names = ("get",)

    def get_queryset(self):
        return super().get_queryset().select_related("lead", "insights")

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.update_insights()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class ReferencePageAttachAssetAPIView(CreateAPIView):
    queryset = ReferencePage.objects.active()
    serializer_class = ReferencePageCustomerAssetAttachSerializer
    lookup_url_kwarg = "id"
    lookup_field = "external_id"

    def get_serializer(self, *args, **kwargs):
        """if an array is passed, set serializer to many"""
        if isinstance(kwargs.get("data", {}), list):
            kwargs["many"] = True
        serializer_class = self.get_serializer_class()
        kwargs["context"] = self.get_serializer_context()
        data = self.request.data.copy()
        if isinstance(data, list):
            [
                d.update({"reference_page": str(self.get_object().external_id)})
                for d in data
            ]
        else:
            data.update({"reference_page": str(self.get_object().external_id)})
        return serializer_class(*args, **kwargs)


class ReferencePageDetachAssetAPIView(DestroyAPIView):
    queryset = ReferencePage.objects.active()
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    serializer_class = ReferencePageCustomerAssetDetachSerializer

    def get_serializer(self, *args, **kwargs):
        """if an array is passed, set serializer to many"""
        if isinstance(kwargs.get("data", {}), list):
            kwargs["many"] = True
        serializer_class = self.get_serializer_class()
        kwargs["context"] = self.get_serializer_context()
        data = self.request.data.copy()
        if isinstance(data, list):
            [
                d.update({"reference_page": str(self.get_object().external_id)})
                for d in data
            ]
        else:
            data.update({"reference_page": str(self.get_object().external_id)})
        return serializer_class(*args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = self.get_object()
        self.perform_destroy(instance, serializer)
        asset_attach_detach.send(sender=instance)
        return Response(status=HTTP_204_NO_CONTENT)

    def perform_destroy(self, instance, serializer):
        """
        Check if validated customer asset id is a part of reference page,
        If it is attached then delete it.
        """
        asset_external_ids = []
        if isinstance(serializer.data, list):
            asset_external_ids = [d["customer_asset"] for d in serializer.data]
        else:
            asset_external_ids = [serializer.data["customer_asset"]]
        for (
            asset_reference
        ) in instance.referencepagecustomerasset_set.all().select_related(
            "customer_asset"
        ):
            if asset_reference.customer_asset.external_id in asset_external_ids:
                asset_reference.delete()
