from django.db.models import Count

from referencecloud.apps.core.queryset import BaseQuerySet


class CustomerAssetQuerySet(BaseQuerySet):
    def exclude_tags(self):
        """Defers loading the tags with the model to conserve n/w bandwidth."""
        return self.filter().defer("tags")

    def insights_by_asset_type(self):
        """Returns the aggregated count of customer assets by type."""
        return self.filter().values("asset_type").annotate(total=Count("asset_type"))


class ThumbnailQuerySet(BaseQuerySet):
    pass


class LogoQuerySet(BaseQuerySet):
    def active(self):
        return self.filter(customer_asset__is_active=True)
