from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView, GenericAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_204_NO_CONTENT
from rest_framework.views import APIView
import json
from referencecloud.apps.core.permissions import IsAuthenticated
from referencecloud.apps.core.models import Settings

from .models import Company, CompanyIndustry
from .serializers import CompanyCreateSerializer, CompanyRetrieveUpdateSerializer
from .utils import get_linkedin_company_list_data_from_rapid_api, get_linkedin_company_data_from_rapid_api
from .filters import LinkedinScapingCompnayDataFilter, LinkedinScapingCompnayListDataFilter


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
                {"name": industry.name, "value": industry.id}
                for industry in CompanyIndustry.objects.all()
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


class CompanyListView(GenericAPIView):
    filterset_class = LinkedinScapingCompnayListDataFilter

    def get(self, request, *args, **kwargs):
        settings = Settings.objects.first()
        company_name = request.GET.get('company_name')
        if company_name:
            if settings.is_company_list_from_rapid_api:
                data = get_linkedin_company_list_data_from_rapid_api(company_name)
                json_data = data['content'].decode('utf-8')
                if not data['status'] == 200:
                    return Response(json_data, status=data['status'])
                else:
                    list_data = json.loads(json_data)
                    return Response(list_data, status=data['status'])
            else:
                company = Company.objects.filter(name__icontains=company_name)
                serializer = CompanyCreateSerializer(company, many=True)
                data = {'results': serializer.data}
                return Response(data, status=HTTP_200_OK)
        else:
            company = Company.objects.active()
            serializer = CompanyCreateSerializer(company, many=True)
            data = {'results': serializer.data}
            return Response(data, status=HTTP_200_OK)


class CompnayDataview(GenericAPIView):
    filterset_class = LinkedinScapingCompnayDataFilter

    def get(self, request, *args, **kwargs):
        settings = Settings.objects.first()
        universal_id = request.GET.get('universal_id')
        if universal_id:
            company = Company.objects.filter(universal_id=universal_id).first()
            if not company and settings.is_company_list_from_rapid_api:
                    data = get_linkedin_company_data_from_rapid_api(universal_id)
                    json_data = data['content'].decode('utf-8')
                    if not data['status'] == 200:
                        response = {
                            json_data
                        }
                        return Response(response, status=data['status'])
                    else:
                        company_data = json.loads(json_data)
                        response = {
                            'company_industry': company_data[0]['Industries'] if company_data[0]['Industries'] else None,
                            'company_size': company_data[0]['CompanySize'] if company_data[0]['CompanySize'] else None
                        }
                        return Response(response, status=data['status'])
            else:
                response = {
                    'company_industry': company.industry.name if company and company.industry.name else None,
                    'company_size': company.get_size_display() if company and company.get_size_display() else None
            } if company else []
                return Response(response, status=HTTP_200_OK)
        else:
            return Response(status=HTTP_204_NO_CONTENT)
