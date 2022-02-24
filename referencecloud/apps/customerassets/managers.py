from django.db import models

from referencecloud.apps.core.managers import BaseManager


class CustomerAssetQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def in_active(self):
        return self.filter(is_active=False)

    def exclude_tags(self):
        """Defers loading the tags with the model to conserve n/w bandwidth."""
        return self.filter().defer("tags")


class ThumbnailManager(BaseManager):
    pass
