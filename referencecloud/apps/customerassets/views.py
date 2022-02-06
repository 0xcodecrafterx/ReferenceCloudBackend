from rest_framework.generics import ListAPIView, ListCreateAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView

from django_filters.rest_framework import DjangoFilterBackend

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .models import CustomerAsset
from .serializers import CustomerAssetCreateSerializer, CustomerAssetHistorySerializer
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
