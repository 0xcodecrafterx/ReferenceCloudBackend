from datetime import timedelta

from django.db.models import Prefetch
from django.utils import timezone

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated
from referencecloud.apps.customerassets.models import Logo, UserReview

from .filters import CustomerAssetFilter
from .models import CustomerAsset, Thumbnail
from .serializers import (
    CustomerAssetCreateSerializer,
    CustomerAssetDetailSerializer,
    CustomerAssetHistorySerializer,
    CustomerAssetListSerializer,
    CustomerAssetSearchSerializer,
    CustomerAssetUpdateSerializer,
    LogoSearchSerializer,
)


class AssetTypeListView(APIView):
    """Asset Type list view."""

    http_method_names = ("get",)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value}
                for value, name in CustomerAsset.AssetType.choices
            ],
            status=HTTP_200_OK,
        )


# TODO: cache this view when we start using it
class RatingListView(APIView):
    """List of ratings."""

    http_method_names = ("get",)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value}
                for value, name in UserReview.Rating.choices
            ],
            status=HTTP_200_OK,
        )


class LogoSearchApiView(ListAPIView):
    """
    Search logo on the basis of:
     1. Name/Title of Logo
     2. Name of Customer
    """

    http_method_names = ("get",)
    serializer_class = LogoSearchSerializer
    filter_backends = [SearchFilter]
    search_fields = [
        "customer_asset__title",
        "customer_asset__customer__name",
    ]
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return (
            Logo.objects.active()
            .filter(customer_asset__company_id=self.request.user.company_id)
            .select_related("customer_asset", "customer_asset__customer")
        )


class CustomerAssetListCreateView(CompanyMixin, ListCreateAPIView):
    """Customer Asset create view.

    The `asset_type` that gets sent to this view decides what validations and fields
    are applicable.

    The common fields are:
    title
    asset_type
    company_size
    company_industry
    customer

    Based on `asset_type` the additional fields to be sent will be as:
    `asset_type` - 1 - Case Study
        asset_file - FileType
    `asset_type` - 2 - Logo
        logo_file - FileType
    `asset_type` - 3 - Testimonial
        content - String text type
    `asset_type` - 4 - Customer Video
        video_url - URL Type
    `asset_type` - 5 - User review
        content - String text type
    """

    queryset = (
        CustomerAsset.objects.active()
        .select_related(
            "customer",
            "case_study",
            "user_review",
            "testimonial",
            "video",
        )
        .prefetch_related("logo")
        .prefetch_related(Prefetch("thumbnails", queryset=Thumbnail.objects.active()))
    )
    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend]
    filterset_class = CustomerAssetFilter

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CustomerAssetCreateSerializer
        return CustomerAssetListSerializer


class CustomerAssetHistoryView(CompanyMixin, ListAPIView):
    queryset = CustomerAsset.objects.active().exclude_tags()
    serializer_class = CustomerAssetHistorySerializer
    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["asset_type"]


class CustomerAssetRetrieveUpdateDestroyAPIView(
    CompanyMixin, RetrieveUpdateDestroyAPIView
):
    """
    Allows to view to delete a customer asset instance using uuid.
    """

    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    queryset = (
        CustomerAsset.objects.active()
        .select_related(
            "customer",
            "case_study",
            "user_review",
            "testimonial",
            "video",
        )
        .prefetch_related("logo")
        .prefetch_related(Prefetch("thumbnails", queryset=Thumbnail.objects.active()))
    )
    serializer_class = CustomerAssetDetailSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ["get", "patch", "options", "delete"]

    def perform_destroy(self, instance):
        instance.delete(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return CustomerAssetUpdateSerializer
        return CustomerAssetDetailSerializer


class CustomerAssetSearchView(CompanyMixin, ListAPIView):
    """Customer Asset search view.

    Gives the ability to search customer assets using customer name and customer asset
    title.
    Also has asset_type filtering for searching assets for a particular type.
    Returns first company industry and first thumbnail from the list of thumbnails.
    """

    queryset = (
        CustomerAsset.objects.active()
        .select_related(
            "customer",
            "case_study",
            "user_review",
            "testimonial",
            "video",
        )
        .prefetch_related("logo")
        .prefetch_related(Prefetch("thumbnails", queryset=Thumbnail.objects.active()))
    )
    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend, SearchFilter]
    serializer_class = CustomerAssetSearchSerializer
    filterset_fields = ["asset_type"]
    search_fields = [
        "title",
        "customer__name",
    ]


class CustomerAssetInsightsView(APIView):
    """List of dashboard insights."""

    http_method_names = ("get",)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        """Get the asset count created in the last 30 days."""
        previous_30_days = timezone.now() - timedelta(days=30)
        # note that we don't take active assets here
        # this is because when you calculate the difference
        customer_asset_counts_earlier = (
            CustomerAsset.objects
            .filter(company=request.user.company_id, created_at__gte=previous_30_days)
            .insights_by_asset_type()
            .values_list("asset_type", "total")
        )
        # the key is asset_type id and the value is total count
        customer_asset_counts_earlier = dict(customer_asset_counts_earlier)
        customer_asset_counts_today = (
            CustomerAsset.objects.active()
            .filter(company=request.user.company_id)
            .insights_by_asset_type()
            .values_list("asset_type", "total")
        )
        # the key is asset_type id and the value is total count
        customer_asset_counts_today = dict(customer_asset_counts_today)

        return Response(
            data=[
                {
                    "asset_type_name": name,
                    "total": customer_asset_counts_today.get(asset_type_id, 0),
                    "change": customer_asset_counts_today.get(asset_type_id, 0)
                    - customer_asset_counts_earlier.get(asset_type_id, 0),
                }
                for asset_type_id, name in CustomerAsset.AssetType.choices
            ],
            status=HTTP_200_OK,
        )
