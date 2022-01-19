from django.db import models
from django.utils.translation import gettext as _

from referencecloud.apps.company.managers import CompanyManager
from referencecloud.apps.core.models import BaseModel


class Company(BaseModel):
    """Top level company model."""

    class Size(models.TextChoices):
        SMALL = "SM", _("1-5")
        MEDIUM = "ME", _("1-10")
        LARGE = "LG", _("10-1000")
        ENTERPRISE = "ENT", _("1000-10000+")

    class Industry(models.TextChoices):
        IT = "IT", _("Information Technology")

    name = models.CharField(max_length=255, help_text=_("Company name, max 255 chars"))
    size = models.CharField(
        max_length=3, choices=Size.choices, help_text=_("What size is your company?")
    )
    industry = models.CharField(
        max_length=3,
        choices=Industry.choices,
        help_text=_("Which industry do you belong to?"),
    )

    objects = CompanyManager()

    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companies"

    def __repr__(self):
        """repr() for class object."""
        return f"<Company: {self.id} - {self.name}>"

    __str__ = __repr__
