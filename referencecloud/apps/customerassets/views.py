from datetime import datetime, timedelta
from typing import Dict

from django.conf import settings
from django.db.models import Count, Prefetch, QuerySet, Sum
from django.utils import timezone

from dateutil.relativedelta import relativedelta
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import SearchFilter
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST
from rest_framework.views import APIView

from referencecloud.apps.core.pagination import CustomPagination
from referencecloud.apps.core.permissions import IsAuthenticated
from referencecloud.apps.customerassets.models import Logo, UserReview

from .filters import CustomerAssetCompanyFieldWiseFilter, CustomerAssetFilter
from .models import CustomerAsset, Thumbnail
from .serializers import (
    CustomerAssetCreateSerializer,
    CustomerAssetDetailSerializer,
    CustomerAssetHistorySerializer,
    CustomerAssetListSerializer,
    CustomerAssetUpdateSerializer,
    LogoSearchSerializer,
    LogoSerializer,
)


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
            .filter(customer_asset__uploaded_by=self.request.user)
            .select_related("customer_asset", "customer_asset__customer")
        )


class CustomerAssetListCreateView(ListCreateAPIView):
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

    def get_queryset(self):
        return (
            CustomerAsset.objects.active()
            .filter(uploaded_by=self.request.user)
            .select_related(
                "customer",
                "case_study",
                "user_review",
                "testimonial",
                "video",
            )
            .order_by("-created_at")
            .prefetch_related("logo")
            .prefetch_related(
                Prefetch("thumbnails", queryset=Thumbnail.objects.active())
            )
        )

    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend]
    filterset_class = CustomerAssetFilter

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CustomerAssetCreateSerializer
        return CustomerAssetListSerializer


class CustomerAssetHistoryView(ListAPIView):
    def get_queryset(self):
        return (
            CustomerAsset.objects.filter(uploaded_by=self.request.user)
            .active()
            .exclude_tags()
            .order_by("-created_at")
        )


    serializer_class = CustomerAssetHistorySerializer
    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["asset_type"]


class CustomerAssetRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    """
    Allows to view to delete a customer asset instance using uuid.
    """

    lookup_url_kwarg = "customerasset_id"
    lookup_field = "external_id"

    def get_queryset(self):
        return (
            CustomerAsset.objects.active()
            .filter(uploaded_by=self.request.user)
            .select_related(
                "customer",
                "case_study",
                "user_review",
                "testimonial",
                "video",
            )
            .order_by("-created_at")
            .prefetch_related("logo")
            .prefetch_related(
                Prefetch("thumbnails", queryset=Thumbnail.objects.active())
            )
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


class CustomerAssetSearchView(ListAPIView):
    """Customer Asset search view.

    Gives the ability to search customer assets using customer name and customer asset
    title.
    Also has asset_type filtering for searching assets for a particular type.
    Returns first company industry and first thumbnail from the list of thumbnails.
    """

    def get_queryset(self):
        return (
            CustomerAsset.objects.active()
            .filter(uploaded_by=self.request.user)
            .select_related(
                "customer",
                "case_study",
                "user_review",
                "testimonial",
                "video",
            )
            .order_by("-created_at")
            .prefetch_related("logo")
            .prefetch_related(
                Prefetch("thumbnails", queryset=Thumbnail.objects.active())
            )
        )

    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = CustomerAssetCompanyFieldWiseFilter
    serializer_class = CustomerAssetListSerializer
    pagination_class = CustomPagination
    filterset_fields = ["asset_type"]
    search_fields = [
        "title",
        "customer__name",
        "company__name",
        "company__size",
        "company__industry__name",
    ]


class CustomerAssetGlobalSearchView(CustomerAssetSearchView):
    """Customer Asset search view.

    Gives the ability to search customer assets using customer name a
    Returns first company industry and first thumbnail from the list of thumbnails.
    """

    search_fields = [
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
            CustomerAsset.objects.filter(
                uploaded_by=request.user, created_at__gte=previous_30_days
            )
            .insights_by_asset_type()
            .values_list("asset_type", "total")
        )
        # the key is asset_type id and the value is total count
        customer_asset_counts_earlier = dict(customer_asset_counts_earlier)
        customer_asset_counts_today = (
            CustomerAsset.objects.filter(uploaded_by=request.user)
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


class CustomerUploadedAssetsCount(APIView):
    http_method_names = ("get",)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        customer_asset_uploaded_counts = (
            CustomerAsset.objects.filter(uploaded_by=request.user)
            .insights_by_asset_type()
            .values_list("total")
            .aggregate(Sum("total"))
        )
        customer_asset_uploaded_counts = dict(customer_asset_uploaded_counts)
        response = {
            "total": customer_asset_uploaded_counts.get("total__sum")
            if customer_asset_uploaded_counts.get("total__sum")
            else 0,
        }
        return Response(
            response,
            status=HTTP_200_OK,
        )


class CustomerAssetDashboardSummaryView(APIView):
    """
    Dashboard summary for customer assets.

    Get the asset count created in the last 2 years till now grouped by month and year
    """

    http_method_names = ("get",)
    permission_classes = (IsAuthenticated,)

    def _form_response(self, from_date: datetime, queryset: QuerySet) -> Dict:
        response_dict = self._get_response_dict(from_date)

        for item in queryset:
            response_dict[f"{item['created_at__month']}"] = item["total"]

        return response_dict

    def _get_response_dict(self, from_date: datetime) -> Dict:
        # we need to generate a dict with all years and months from: from_date
        response_data = {}
        for count in range(13):  # total 13
            calculated_Date = from_date + relativedelta(month=count)
            response_data[f"{calculated_Date.month}"] = 0

        return response_data

    def get(self, request, *args, **kwargs):
        year_wise_data = timezone.now()
        year = year_wise_data.strftime("%Y")
        # not taking active assets since customer would like to see the total assets
        # that month
        # TODO: maybe subject to change, ask PM
        customer_asset_counts = (
            CustomerAsset.objects.filter(
                uploaded_by=request.user, created_at__year=year
            )
            .values("created_at__year", "created_at__month")
            .annotate(total=Count("id"))
            .order_by("created_at__month", "created_at__year")
        )

        return Response(
            data=self._form_response(year_wise_data, customer_asset_counts),
            status=HTTP_200_OK,
        )


class LogoMakeDefault(generics.GenericAPIView):
    permission_classes = [
        IsAuthenticated,
    ]
    queryset = Logo.objects.all()

    def patch(self, request, customerasset_id, logo_id, *args, **kwargs):
        ca_instance = CustomerAsset.objects.filter(external_id=customerasset_id)
        if ca_instance:
            all_logos = self.queryset.filter(
                customer_asset__external_id=customerasset_id
            )
            all_logos.update(is_default=False)
            logo_instance = all_logos.filter(
                customer_asset__external_id=customerasset_id, external_id=logo_id
            )
            if logo_instance:
                logo_instance.update(is_default=True)
                return Response(status=HTTP_204_NO_CONTENT)
            else:
                return Response(data={"default": "logo not exists"})
        else:
            return Response(data={"default": "customer asset not exists"})


class AdditionLogoCreateView(CreateAPIView):
    parser_classes = (MultiPartParser,)
    serializer_class = LogoSerializer
    permission_classes = (IsAuthenticated,)

    def post(self, request, customerasset_id, *args, **kwargs):
        instance = CustomerAsset.objects.filter(
            external_id__iexact=customerasset_id
        ).first()
        if instance and instance.get_asset_type_display() == "Logo":
            serilaizer = LogoSerializer(data=request.data, context={"request": request})
            serilaizer.is_valid(raise_exception=True)
            data = request.data.dict()
            data["is_default"] = True if data["is_default"] == "true" else False
            if data["is_default"]:
                Logo.objects.filter(customer_asset=instance).update(is_default=False)
            logos = instance.create_asset_type_instance([data])
            return Response(LogoSerializer(instance=logos[0]).data)
        else:
            return Response(
                data={"default": "customer asset is not valid"},
                status=HTTP_400_BAD_REQUEST,
            )


class AdditionLogoDeleteView(DestroyAPIView):
    lookup_url_kwarg = "logo_id"
    lookup_field = "external_id"
    permission_classes = (IsAuthenticated,)
    serializer_class = LogoSerializer

    def get_queryset(self):
        return Logo.objects.active().filter(
            customer_asset__uploaded_by=self.request.user
        )


class DefaultThumbnailListView(APIView):
    """List view for returning list of default thumbanils."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        return Response(
            data=settings.DEFAULT_THUMBNAIL_IMAGES,
            status=HTTP_200_OK,
        )
