from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveDestroyAPIView,
)
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .filters import CustomerAssetFilter
from .models import CustomerAsset
from .utils import parse_pdf
from .serializers import (
    CustomerAssetCreateSerializer,
    CustomerAssetDetailSerializer,
    CustomerAssetHistorySerializer,
    CustomerAssetListSerializer,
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
            "case_study",
            "user_review",
            "testimonial",
            "video",
        )
        .prefetch_related("logo", "thumbnails")
    )
    permission_classes = (IsAuthenticated,)
    filter_backends = [DjangoFilterBackend]
    filterset_class = CustomerAssetFilter

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CustomerAssetCreateSerializer
        return CustomerAssetListSerializer

    def perform_create(self, serializer):
        """
        Generated thumbnail for case_study asset type if not present in request data
        and send it to data
        """
        request = serializer.context['request']
        thumbnails = request.data.get('thumbnails[0]file', [])
        asset_file = request.data.get('case_study.asset_file')
        asset_type = request.data.get('asset_type')
        if len(thumbnails) == 0 and asset_file and asset_type == str(CustomerAsset.AssetType.CASE_STUDY):
            memory_file = parse_pdf(asset_file, in_memory=True)
            request.data['thumbnails'] = [{'file': memory_file}]
            serializer.save(thumbnails=[{'file': memory_file}])
        else:
            serializer.save()


class CustomerAssetHistoryView(CompanyMixin, ListAPIView):
    queryset = CustomerAsset.objects.active()
    serializer_class = CustomerAssetHistorySerializer
    permission_classes = (IsAuthenticated,)


class CustomerAssetRetrieveDestroyAPIView(CompanyMixin, RetrieveDestroyAPIView):
    """
    Allows to view to delete a customer asset instance using uuid.
    """

    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    queryset = CustomerAsset.objects.active()
    serializer_class = CustomerAssetDetailSerializer
    permission_classes = (IsAuthenticated,)

    def perform_destroy(self, instance):
        instance.delete(user=self.request.user)
