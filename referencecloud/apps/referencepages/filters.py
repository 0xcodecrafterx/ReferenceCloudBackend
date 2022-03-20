
from django_filters import rest_framework as filters

from .models import ReferencePage

class ReferencePageFilter(filters.FilterSet):

    class Meta:
        model = ReferencePage
        fields = ("status",)
