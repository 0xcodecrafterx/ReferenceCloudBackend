from rest_framework.generics import ListCreateAPIView
from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .filters import CustomerFilter, ProspectFilter
from .models import Customer, Prospect
from .serializers import CustomerCreateSerializer, ProspectCreateSerializer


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
