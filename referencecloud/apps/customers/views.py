import json
from rest_framework.generics import ListCreateAPIView, GenericAPIView
from rest_framework.response import Response
from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .filters import CustomerFilter, ProspectFilter, LinkedinScapingFilter
from .models import Customer, Prospect
from .serializers import CustomerCreateSerializer, ProspectCreateSerializer
from .utils import get_linkedin_data_from_rapid_api


class CustomerListCreateView(CompanyMixin, ListCreateAPIView):
    """
    Company create/list/search view.

    This will filter out customers by company automatically.
    In case the API is used with superadmin credentials, it'll filter records created
    without a company.
    """

    queryset = Customer.objects.active()
    serializer_class = CustomerCreateSerializer
    permission_classes = (IsAuthenticated,)
    filterset_class = CustomerFilter

class ProspectListCreateView(ListCreateAPIView):

    queryset = Prospect.objects.active()
    serializer_class = ProspectCreateSerializer
    permission_classes = (IsAuthenticated,)
    filterset_class = ProspectFilter

class LinkedinScapingDataView(GenericAPIView):
    permission_classes = (IsAuthenticated,)
    filterset_class = LinkedinScapingFilter

    def get(self, request, *args, **kwargs):
        prospect_id = request.GET.get('prospect_id')
        universal_id = request.GET.get('universal_id')
        
        if universal_id:
            data = get_linkedin_data_from_rapid_api(universal_id)
            return Response(data)

        prospect = Prospect.objects.filter(external_id__iexact=prospect_id).first()
        if prospect:
            data = get_linkedin_data_from_rapid_api(prospect.universal_id)
            return Response(data)
        else:
            return Response({'detail':'Prospect dose not exitst'}) 
        