from django.db.models import Manager


class BaseManager(Manager):
    """Base manager for models."""

    def active(self):
        """Active model objects only."""
        return super().get_queryset().filter(is_active=True)

    def in_active(self):
        """Inactive model objects only."""
        return super().get_queryset().filter(is_active=False)
