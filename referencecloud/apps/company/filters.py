from django_filters import rest_framework as filters


class LinkedinScapingCompnayListDataFilter(filters.FilterSet):
    company_name = filters.CharFilter()

    class Meta:
        fields = ("company_name",)


class LinkedinScapingCompnayDataFilter(filters.FilterSet):
    universal_id = filters.CharFilter()

    class Meta:
        fields = ("universal_id",)
