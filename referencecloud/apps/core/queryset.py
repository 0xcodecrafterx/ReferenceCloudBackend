from django.db import models


class BaseQuerySet(models.QuerySet):
    """Base queryset/manager for models."""

    def active(self):
        return self.filter(is_active=True)

    def in_active(self):
        return self.filter(is_active=False)
