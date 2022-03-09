from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.status import HTTP_200_OK
from rest_framework.generics import ListAPIView

from referencecloud.apps.customerassets.models import UserReview, Logo
from .serializers import LogoSearchSerializer


class RatingListView(APIView):
    """Company industry list view for company signup."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value}
                for value, name in UserReview.Rating.choices
            ],
            status=HTTP_200_OK,
        )


class LogoSearchApiView(ListAPIView):
    http_method_names = ('get',)
    serializer_class = LogoSearchSerializer

    def get_queryset(self):
        return Logo.objects.active().select_related(
            'customer_asset', 'customer_asset__customer'
        )