from django.core.validators import validate_image_file_extension
from django.db import models
from django.utils.translation import gettext as _

from phonenumber_field.modelfields import PhoneNumberField

from referencecloud.apps.core.models import BaseModel
from referencecloud.apps.core.validators import ImageValidator
from safedelete.models import SOFT_DELETE_CASCADE, SOFT_DELETE

from .queryset import TemplateQuerySet
from .utils import lead_image_path, banner_file_path

# Create your models here.


class Template(BaseModel):
    class Meta:
        verbose_name = _("template")
        verbose_name_plural = _("templates")

    objects = TemplateQuerySet.as_manager()

    def __repr__(self):
        """repr() for customer object."""
        return f"<Template: {self.external_id}>"

    __str__ = __repr__


class ReferencePage(BaseModel):
    class Status(models.IntegerChoices):
        DRAFT = 1, _("Case Study")
        PUBLISHED = 2, _("Logo")

    title = models.CharField(
        max_length=255, help_text=_("Title for the Asset"), null=True, blank=True
    )

    company = models.ForeignKey(
        "company.Company",
        null=True,
        blank=True,
        help_text=_("Company to which this ReferencePage belongs"),
        on_delete=models.CASCADE,
        related_name=_("reference_pages"),
        # do not delete assets when company is deleted, mark them is_active=False
    )

    banner_file = models.FileField(
        upload_to=banner_file_path,
        max_length=512,
        help_text=_("Banner file"),
        blank=True,
        null=True
    )

    template_id = models.ForeignKey(
        "referencepages.Template",
        on_delete=models.CASCADE,
        related_name="template",
        help_text=_("Template Used for this ReferencePage"),
    )

    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="refrencepage_created",
        help_text=_("User who created this customer."),
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="refrencepage_updated",
        help_text=_("User who updated this customer."),
    )
    referred_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="refrencepage_referred",
        help_text=_("User who referred this customer."),
    )

    status = models.PositiveIntegerField(choices=Status.choices, default=Status.DRAFT)

    custom_data = models.JSONField(default=dict, null=True, blank=True)

    customer_assets = models.ManyToManyField(
        "customerassets.CustomerAsset",
        through="ReferencePageCustomerAsset",
        related_name="reference_pages",
    )
    _safedelete_policy = SOFT_DELETE_CASCADE

    class Meta:
        verbose_name = _("referencepage")
        verbose_name_plural = _("referencepages")

    def __repr__(self):
        """repr() for customer object."""
        return f"<ReferencePage: {self.external_id} - {self.id} - {self.title}>"

    __str__ = __repr__


class ReferencePageCustomerAsset(BaseModel):
    referencepage = models.ForeignKey(
        "referencepages.ReferencePage",
        related_name="reference_customer_assets",
        on_delete=models.CASCADE,
    )
    customer_asset = models.ForeignKey(
        "customerassets.CustomerAsset",
        related_name="customer_asset_references",
        on_delete=models.CASCADE,
    )
    sort_order = models.PositiveIntegerField()

    _safedelete_policy = SOFT_DELETE

    class Meta:
        verbose_name = _("referencepage_customer_asset")
        verbose_name_plural = _("referencepage_customer_assets")

    def __repr__(self):
        """repr() for customer object."""
        return f"<ReferencePageCustomerAsset: {self.referencepage} - {self.customer_asset} - {self.sort_order}>"

    __str__ = __repr__


class ReferencePageLead(models.Model):
    referencepage = models.OneToOneField(
        "referencepages.ReferencePage",
        on_delete=models.CASCADE,
        help_text=_("ReferencePage this lead belongs to"),
        related_name="lead_info",
    )
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    avatar = models.ImageField(
        upload_to=lead_image_path,
        blank=True,
        null=True,
        validators=[validate_image_file_extension],
    )
    phone_number = PhoneNumberField(blank=True)


    class Meta:
        verbose_name = _("referencepage_lead")
        verbose_name_plural = _("referencepage_leads")

    def __repr__(self):
        """repr() for customer object."""
        return f"<ReferencePageCustomerAsset: {self.referencepage} - {self.full_name}>"

    @property
    def full_name(self):
        return f"{self.first_name if self.first_name else ''} {self.last_name if self.last_name else ''}"

    __str__ = __repr__
