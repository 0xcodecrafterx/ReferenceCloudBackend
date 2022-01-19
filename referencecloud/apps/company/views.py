from rest_framework.generics import CreateAPIView

from .models import Company
from .serializers import CompanySerializer


class CompanyCreateView(CreateAPIView):
    """Company create view for signups."""

    queryset = Company.objects.active()
    serializer_class = CompanySerializer
