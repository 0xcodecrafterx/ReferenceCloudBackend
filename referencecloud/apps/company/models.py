from django.conf import settings
from django.db import models
from django.utils.translation import gettext as _

from safedelete.models import SOFT_DELETE_CASCADE

from referencecloud.apps.company.queryset import CompanyQuerySet
from referencecloud.apps.core.models import BaseModel


class CompanyIndustry(BaseModel):
    name = models.CharField(max_length=255, unique=True)

    def __repr__(self):
        """repr() for class object."""
        return self.name

    __str__ = __repr__


class Company(BaseModel):
    """Top level company model."""

    class Size(models.TextChoices):
        SELF = "SELF", _("Myself Only")
        SMALL_10 = "S1", _("1-10 employees")
        SMALL_50 = "S5", _("11-50 employees")
        SMALL_200 = "S2", _("51-200 employees")
        MEDIUM_500 = "M5", _("201-500 employees")
        MEDIUM_1000 = "M1", _("501-1000 employees")
        LARGE_5000 = "LG5", _("1001-5000 employees")
        LARGE_10000 = "LG1", _("5001-10,000 employees")
        ENTERPRISE = "ENT", _("10,001+ employees")

    _safedelete_policy = SOFT_DELETE_CASCADE
    name = models.CharField(max_length=255, help_text=_("Company name, max 255 chars"))
    size = models.CharField(
        max_length=4, choices=Size.choices, help_text=_("What size is your company?")
    )
    industry = models.ForeignKey(
        CompanyIndustry,
        help_text=_("Which industry do you belong to?"),
        on_delete=models.PROTECT,
    )
    universal_id = models.CharField(
        max_length=255,
        help_text=_(
            "Universal id for the company. "
            "Helps to get company size and industry using LinkedIn API"
        ),
        null=True,
        blank=True,
        unique=True,
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="company_updated",
        help_text=_("User who updated this company."),
    )

    objects = CompanyQuerySet.as_manager()

    @property
    def allowed_asset_count(self):
        """
        This can later be replaced by a subscription model latest.
        :return: int count of customer assets this customer is allowed
        """
        return settings.ASSET_COUNT

    class Meta:
        verbose_name = _("company")
        verbose_name_plural = _("companies")

    def __repr__(self):
        """repr() for class object."""
        return f"<Company: {self.id} - {self.name}>"

    __str__ = __repr__
