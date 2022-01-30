from rest_framework.generics import ListCreateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated


from .models import CustomerAsset
from .serializers import CustomerAssetCreateSerializer


class CustomerAssetListCreateView(CompanyMixin, ListCreateAPIView):
    """Customer Asset create view for signup."""

    queryset = CustomerAsset.objects.active()
    serializer_class = CustomerAssetCreateSerializer
    permission_classes = (IsAuthenticated,)


class AssetTypeListApiView(APIView):
    """Asset Type list view."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value} for value, name in CustomerAsset.AssetType.choices
            ],
            status=HTTP_200_OK,
        )
