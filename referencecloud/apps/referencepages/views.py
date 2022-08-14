import uuid

from django.db.models import Sum
from django.shortcuts import get_object_or_404

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    GenericAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.response import Response
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_404_NOT_FOUND,
)
from rest_framework.views import APIView

from referencecloud.apps.core.pagination import CustomPagination
from referencecloud.apps.core.permissions import IsAuthenticated
from referencecloud.apps.notifications.models import Notification

from .filters import ReferencePageFilter
from .models import Insights, ReferencePage, ReferencePageCustomerAsset, Template
from .serializers import (
    ReferencePageCreateSerializer,
    ReferencePageCustomerAssetAttachSerializer,
    ReferencePageCustomerAssetDetachSerializer,
    ReferencePageDetailSerializer,
    ReferencePageInsightDetailSerializer,
    ReferencePageListSerializer,
    ReferencePagePublishSerializer,
    ReferencePageShareByEmailSerializer,
    ReferencePageUpdateSerializer,
    TemplateListSerializer,
)
from .signals import asset_attach_detach


class ReferencePageListCreateView(ListCreateAPIView):
    queryset = ReferencePage.objects.active()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReferencePageFilter
    permission_classes = [
        IsAuthenticated,
    ]
    pagination_class = CustomPagination

    def get_queryset(self):
        user = self.request.user
        return super().get_queryset().filter(created_by=user).order_by("-created_at")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ReferencePageCreateSerializer
        return ReferencePageListSerializer


class ReferencePageRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = "referencepage_id"
    lookup_field = "external_id"
    permission_classes = (IsAuthenticated,)
    serializer_class = ReferencePageDetailSerializer
    queryset = ReferencePage.objects.active()
    http_method_names = ["get", "patch", "options", "delete"]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            user = self.request.user
            return (
                super()
                .get_queryset()
                .filter(created_by=user)
                .select_related("lead", "insights")
            )
        return super().get_queryset()

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return ReferencePageUpdateSerializer
        return ReferencePageDetailSerializer

    def get(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.update_insights()
        if self.request.user.is_authenticated:
            Notification.objects.create(
                reference_page=instance,
                description=f"{self.request.user.company.name} viewed your {instance.name}"
                if not instance.name == "null"
                else f"{self.request.user.company.name} viewed your Reference page",
            )
        serializer = ReferencePageDetailSerializer(
            instance, context={"request": request}
        )
        return Response(serializer.data)


class ReferencePageViewOnly(ReferencePageRetrieveUpdateDestroyAPIView):
    permission_classes = []
    http_method_names = ["get"]


class ReferencePageInsightRetrieveAPIView(RetrieveAPIView):
    lookup_url_kwarg = "referencepage_id"
    lookup_field = "external_id"
    serializer_class = ReferencePageInsightDetailSerializer
    queryset = ReferencePage.objects.active()

    def get_queryset(self):
        user = self.request.user
        return super().get_queryset().filter(created_by=user).select_related("insights")


class ReferencePageInsightsAPIView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        queryset = Insights.objects.filter(
            reference_page__created_by=request.user
        ).aggregate(page_views=Sum("page_views"), downloads=Sum("downloads"))

        return Response(
            data=queryset,
            status=HTTP_200_OK,
        )


# Public API view
# TODO: Change serializer as needed later, since we don't want any info leak
class ReferencePageRetrieveAPIView(RetrieveAPIView):
    """
    This is used to get the public information to view for the reference page.

    Increments the page view count everytime a page is accessed.
    """

    lookup_url_kwarg = "referencepage_id"
    lookup_field = "external_id"
    serializer_class = ReferencePageDetailSerializer
    queryset = ReferencePage.objects.active()
    http_method_names = ("get",)

    def get_queryset(self):
        user = self.request.user
        return (
            super()
            .get_queryset()
            .filter(created_by=user)
            .select_related("lead", "insights")
        )

    def get(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.update_insights()
        Notification.objects.create(
            reference_page=instance,
            description=f"{self.request.user.company.name} viewed your {instance.name}"
            if not instance.name == "null"
            else f"{self.request.user.company.name} viewed your Reference page",
        )
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class ReferencePageAttachAssetAPIView(CreateAPIView):
    queryset = ReferencePage.objects.active()
    serializer_class = ReferencePageCustomerAssetAttachSerializer
    lookup_url_kwarg = "referencepage_id"
    lookup_field = "external_id"

    def get_queryset(self):
        user = self.request.user
        return super().get_queryset().filter(created_by=user)

    def get_serializer(self, *args, **kwargs):
        """if an array is passed, set serializer to many"""
        kwargs["many"] = True
        serializer_class = self.get_serializer_class()
        kwargs["context"] = self.get_serializer_context()
        data = self.request.data.copy()
        if isinstance(data, list):
            [
                d.update({"reference_page": str(self.get_object().external_id)})
                for d in data
            ]
        return serializer_class(*args, **kwargs)


class ReferencePageDetachAssetAPIView(DestroyAPIView):
    serializer_class = ReferencePageCustomerAssetDetachSerializer

    def get_queryset(self):
        user = self.request.user
        return (
            ReferencePageCustomerAsset.objects.active()
            .filter(created_by=user)
            .select_related("reference_page")
        )

    def destroy(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        external_ids = [d["external_id"] for d in serializer.data]
        if external_ids:
            items = (
                self.get_queryset()
                .filter(external_id__in=external_ids)
                .only("external_id", "reference_page")
            )
            for item in items:
                item.delete()
                asset_attach_detach.send(
                    sender="customer_asset_detach", reference_page=item.reference_page
                )
        return Response(status=HTTP_204_NO_CONTENT)


class ReferencePageShareByEmailAPIView(CreateAPIView):
    lookup_url_kwarg = "referencepage_id"
    lookup_field = "external_id"
    permission_classes = (IsAuthenticated,)
    serializer_class = ReferencePageShareByEmailSerializer
    queryset = ReferencePage.objects.active()

    def get_queryset(self):
        user = self.request.user
        return super().get_queryset().filter(created_by=user)

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.data["email"]
        instance = self.get_object()
        instance.share_by_email(email=email)
        return Response({"message": "E-Mail Sent"}, status=HTTP_201_CREATED)


class TemplateListView(ListAPIView):
    queryset = Template.objects.active()
    permission_classes = (IsAuthenticated,)
    serializer_class = TemplateListSerializer


class ReferencePagePublishView(GenericAPIView):
    serializer_class = ReferencePagePublishSerializer
    permission_classes = [
        IsAuthenticated,
    ]

    def patch(self, request, referencepage_id, *args, **kwargs):
        user = self.request.user
        instance = ReferencePage.objects.filter(
            external_id__iexact=referencepage_id
        ).filter(created_by=user)
        if instance.exists():
            instance.update(status="published")
            return Response(status=HTTP_204_NO_CONTENT)
        else:
            return Response(status=HTTP_404_NOT_FOUND)


class DuplicateReferencePageCreateView(GenericAPIView):
    permission_classes = [
        IsAuthenticated,
    ]
    queryset = ReferencePage.objects.all()

    def get_queryset(self):
        user = self.request.user
        return super().get_queryset().filter(created_by=user)

    def post(self, request, referencepage_id, *args, **kwargs):
        instance = get_object_or_404(
            ReferencePage, external_id__iexact=referencepage_id
        )
        instance.external_id = uuid.uuid4()
        instance.name = f"Copy from {instance.name}"
        instance.id = None
        instance.save()
        Insights.objects.create(reference_page=instance)
        serializer = ReferencePageDetailSerializer(instance=instance)
        return Response(serializer.data, status=HTTP_201_CREATED)
