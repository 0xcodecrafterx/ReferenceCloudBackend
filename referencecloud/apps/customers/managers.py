from referencecloud.apps.core.managers import BaseManager


class CustomerManager(BaseManager):

    def active(self):
        """Active model objects only."""
        qs = self.get_queryset()
        return qs.filter(is_active=True)
