from referencecloud.apps.core.queryset import BaseQuerySet


class CustomerAssetQuerySet(BaseQuerySet):
    def exclude_tags(self):
        """Defers loading the tags with the model to conserve n/w bandwidth."""
        return self.filter().defer("tags")


class ThumbnailQuerySet(BaseQuerySet):
    pass


class LogoQuerySet(BaseQuerySet):
    def active(self):
        return self.filter(customer_asset__is_active=True)
