from django.db import models
from django.utils.translation import gettext as _

from referencecloud.apps.core.models import BaseModel
from referencecloud.apps.customers.managers import CustomerManager


class Customer(BaseModel):
    """Hold information about each customer that company has."""

    name = models.CharField(max_length=255, help_text=_("Customer name, max 255 chars"))
    company = models.ForeignKey(
        "company.Company",
        null=True,
        blank=True,
        help_text=_("Company this customer is associated with."),
        on_delete=models.CASCADE,
        related_name=_("customers"),
        # we'd want to delete the related customers when a company is deleted
    )
    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="customers_created",
        help_text=_("User who created this customer."),
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="customers_updated",
        help_text=_("User who updated this customer."),
    )

    objects = CustomerManager()

    class Meta:
        verbose_name = _("customer")
        verbose_name_plural = _("customers")

    def __repr__(self):
        """repr() for customer object."""
        return f"<Customer: {self.external_id} - {self.id} - {self.name}>"

    __str__ = __repr__

    def clean(self, *args, **kwargs):
        """Override clean method for custom validation/cleaning of fields."""
        self._clean_name()
        super(BaseModel, self).clean(*args, **kwargs)

    def _clean_name(self):
        """Capitalize the customer name to keep it UI friendly."""
        self.name = " ".join(item.capitalize() for item in self.name.split(" "))

    def delete(self, user):
        """Soft delete customer."""
        self.is_active = False
        self.updated_by = user
        self.save(no_validate=True, update_fields=("is_active", "updated_by"))
