from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, CreateAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_201_CREATED
from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .filters import ReferencePageFilter
from .models import ReferencePage
from .serializers import (
    ReferencePageCreateSerializer,
    ReferencePageDetailSerializer,
    ReferencePageListSerializer,
    ReferencePageUpdateSerializer,
    ReferencePageShareByEmailSerializer
)


class ReferencePageListCreateView(CompanyMixin, ListCreateAPIView):
    queryset = ReferencePage.objects.active()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReferencePageFilter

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
    queryset = ReferencePage.objects.select_related("lead")
    http_method_names = ["get", "patch", "options", "delete"]

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return ReferencePageUpdateSerializer
        return ReferencePageDetailSerializer

class ReferencePageShareByEmailAPIView(CompanyMixin, CreateAPIView):
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    serializer_class = ReferencePageShareByEmailSerializer
    queryset = ReferencePage.objects.active()

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email =  serializer.data['email']
        instance =  self.get_object()
        instance.share_by_email(email=email)
        return  Response({'message': 'Mail Sent'}, status=HTTP_201_CREATED)


