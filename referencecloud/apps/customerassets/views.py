from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView

from django_filters.rest_framework import DjangoFilterBackend

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .models import CustomerAsset
from .serializers import CustomerAssetCreateSerializer, CustomerAssetHistorySerializer,CompanyRetrieveUpdateDestroySerializer
from .filters import CustomerAssetFilter, CustomerAssetSearchFilter


class CustomerAssetListCreateView(CompanyMixin, ListCreateAPIView):
    """Customer Asset create view for custom asset creation
        for explicitly passing thumbnails, please provie fields as
        thumbnail_0 - file
        thumbnail_1 - file
    """

    queryset = CustomerAsset.objects.active().select_related("customer", "company").prefetch_related("thumbnails")
    serializer_class = CustomerAssetCreateSerializer
    permission_classes = (IsAuthenticated,)
    filter_class = CustomerAssetFilter
    filter_backends = [DjangoFilterBackend, CustomerAssetSearchFilter]
    search_fields = ['company_industry']


class CustomerAssetRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = CustomerAsset.objects.active().select_related("customer", "company").prefetch_related("thumbnails")
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    queryset = CustomerAsset.objects.active()
    serializer_class = CompanyRetrieveUpdateDestroySerializer
    permission_classes = (IsAuthenticated,)

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()


class CustomerAssetHistoryView(CompanyMixin, ListAPIView):
    queryset = CustomerAsset.objects.active()
    serializer_class = CustomerAssetHistorySerializer
    permission_classes = (IsAuthenticated,)


class AssetTypeListView(APIView):
    """Asset Type list view."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value}
                for value, name in CustomerAsset.AssetType.choices
            ],
            status=HTTP_200_OK,
        )
