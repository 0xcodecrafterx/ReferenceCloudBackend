from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView

from referencecloud.apps.core.permissions import IsAuthenticated

from .models import Company
from .serializers import CompanyCreateSerializer, CompanyRetrieveUpdateSerializer


class CompanyCreateView(CreateAPIView):
    """Company create view for signup."""

    queryset = Company.objects.active()
    serializer_class = CompanyCreateSerializer


class CompanyRetrieveUpdateView(RetrieveUpdateAPIView):
    """
    Company GET/Update view.
    TODO: Needs a permission class when we have one!
    """

    lookup_url_kwarg = "company_id"
    lookup_field = "external_id"
    queryset = Company.objects.active()
    serializer_class = CompanyRetrieveUpdateSerializer
    permission_classes = (IsAuthenticated,)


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


class CompanyPlanInfoView(APIView):
    """
    Company plan information GET view.
    This is used on the dashboard to show allowed and current asset count.
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        company = request.user.company

        return Response(
            data={
                "total": company.company_assets.active().count(),
                "allowed": company.allowed_asset_count,
            },
            status=HTTP_200_OK,
        )
