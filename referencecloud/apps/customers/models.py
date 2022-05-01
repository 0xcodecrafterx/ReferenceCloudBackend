from django.db import models
from django.utils.translation import gettext as _
from django.contrib.postgres.fields import ArrayField

from referencecloud.apps.core.models import BaseModel
from referencecloud.apps.customers.queryset import CustomerQuerySet, ProspectQuerySet
from referencecloud.apps.company.models import Company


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
    prospect = models.ForeignKey(
        "customers.Prospect",
        null=True,
        blank=True,
        help_text=_("Prospect for this customer."),
        on_delete=models.CASCADE,
        related_name=_("related_customers"),
    )

    company_size = models.CharField(
        max_length=4,
        choices=Company.Size.choices,
        help_text=_("Company size for this asset"),
        null=True,
        blank=True,
    )
    company_industry = ArrayField(
        models.PositiveIntegerField(
            choices=Company.Industry.choices,
            help_text=_("Which industry do you belong to?"),
            default=0,
        ),
        size=20,  # 20 industry relations at max?
        help_text=_("Company industries this asset is related to"),
        blank=True,
        default=list,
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

    objects = CustomerQuerySet.as_manager()

    class Meta:
        verbose_name = _("customer")
        verbose_name_plural = _("customers")

    @property
    def company_industry_display(self):
        print("this is")
        company_industries_dict = dict(Company.Industry.choices)
        return [company_industries_dict.get(ci) for ci in self.company_industry]

    def __repr__(self):
        """repr() for customer object."""
        return f"<Customer: {self.external_id} - {self.name}>"

    __str__ = __repr__

    def clean(self, *args, **kwargs):
        """Override clean method for custom validation/cleaning of fields."""
        self._clean_name()
        super(BaseModel, self).clean(*args, **kwargs)

    def _clean_name(self):
        """Capitalize the customer name to keep it UI friendly."""
        self.name = " ".join(item.capitalize() for item in self.name.split(" "))


class Prospect(BaseModel):
    name = models.CharField(max_length=255, help_text=_("Customer name, max 255 chars"))
    universal_id = models.CharField(
        max_length=255,
        unique=True,
        help_text=_(
            "Universal id for the company. "
            "Helps to get company size and industry using LinkedIn API"
        ),
    )
    logo_url = models.URLField(
        max_length=500, help_text=_("Logo url from the Rapid API.")
    )
    company_size = models.CharField(max_length=64, blank=True, null=True)
    company_industry = models.CharField(max_length=255, blank=True, null=True)

    objects = ProspectQuerySet.as_manager()

    class Meta:
        verbose_name = _("prospect")
        verbose_name_plural = _("prospects")

    def __repr__(self):
        """repr() for prospect object."""
        return f"<Prospect: {self.external_id} - {self.name} - {self.universal_id}>"

    __str__ = __repr__
