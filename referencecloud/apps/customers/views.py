from rest_framework.generics import ListCreateAPIView

from referencecloud.apps.core.mixins import CompanyMixin
from referencecloud.apps.core.permissions import IsAuthenticated

from .models import Customer
from .serializers import CustomerCreateSerializer


class CustomerListCreateView(CompanyMixin, ListCreateAPIView):
    """Company create view for signup."""

    queryset = Customer.objects.active()
    serializer_class = CustomerCreateSerializer
    permission_classes = (IsAuthenticated,)
