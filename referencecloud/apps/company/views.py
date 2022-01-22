from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView

from .models import Company
from .serializers import CompanySerializer


class CompanyCreateView(CreateAPIView):
    """Company create view for signup."""

    queryset = Company.objects.active()
    serializer_class = CompanySerializer


class CompanyIndustryListView(APIView):
    """Company industry list view for company signup."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value}
                for value, name in Company.Industry.choices
            ],
            status=HTTP_200_OK,
        )


class CompanySizeListView(APIView):
    """Company size list view for company signup."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        return Response(
            data=[
                {"name": name, "value": value} for value, name in Company.Size.choices
            ],
            status=HTTP_200_OK,
        )
