from rest_framework.generics import ListCreateAPIView, RetrieveAPIView

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .models import ReferencePage
from .serializers import (
    ReferencePageCreateSerializer,
    ReferencePageDetailSerializer,
    ReferencePageListSerializer,
)


class ReferencePageListCreateView(CompanyMixin, ListCreateAPIView):
    queryset = ReferencePage.objects.all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ReferencePageCreateSerializer
        return ReferencePageListSerializer


class ReferencePageRetrieveAPIView(CompanyMixin, RetrieveAPIView):
    lookup_url_kwarg = "id"
    lookup_field = "external_id"
    permission_classes = (IsAuthenticated,)
    serializer_class = ReferencePageDetailSerializer
    queryset = ReferencePage.objects.select_related("lead_info")
