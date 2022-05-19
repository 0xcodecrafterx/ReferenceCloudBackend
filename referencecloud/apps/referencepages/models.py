from django.core.validators import validate_image_file_extension
from django.db import models
from django.utils.translation import gettext as _

from phonenumber_field.modelfields import PhoneNumberField
from safedelete.models import HARD_DELETE, SOFT_DELETE_CASCADE

from referencecloud.apps.core.models import BaseModel

from .queryset import (
    ReferencePageCustomerAssetQuerySet,
    ReferencePageQuerySet,
    TemplateQuerySet,
)
from .utils import banner_file_path, lead_image_path


class Template(BaseModel):
    name = models.CharField(max_length=255)

    class Meta:
        verbose_name = _("template")
        verbose_name_plural = _("templates")

    objects = TemplateQuerySet.as_manager()

    def __repr__(self):
        """repr() for customer object."""
        return f"<Template: {self.external_id} - {self.name}>"

    __str__ = __repr__


class ReferencePage(BaseModel):
    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        PUBLISHED = "published", _("Published")

    name = models.CharField(max_length=255)
    banner_title = models.CharField(
        max_length=255,
        help_text=_("Banner Title for the ReferencePage"),
        null=True,
        blank=True,
    )
    company = models.ForeignKey(
        "company.Company",
        help_text=_("Company to which this ReferencePage belongs"),
        on_delete=models.CASCADE,
        related_name=_("reference_pages"),
        # do not delete ReferencePage when company is deleted, mark them is_active=False
    )
    customer = models.ForeignKey(
        "customers.Customer",
        help_text=_("Prospect for the reference page"),
        on_delete=models.SET_NULL,
        related_name=_("reference_pages"),
        blank=True,
        null=True,
        # do not delete ReferencePage when company is deleted, mark them is_active=False
    )

    banner_file = models.FileField(
        upload_to=banner_file_path,
        max_length=512,
        help_text=_("Banner file"),
        blank=True,
        null=True,
    )
    template = models.ForeignKey(
        "referencepages.Template",
        on_delete=models.CASCADE,
        related_name="template",
        help_text=_("Template Used for this ReferencePage"),
    )
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="reference_pages_created",
        help_text=_("User who created this Reference Page"),
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reference_pages_updated",
        help_text=_("User who updated this Reference Page."),
    )
    referred_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="reference_pages_referred",
        help_text=_("User who referred this Reference Page."),
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    custom_data = models.JSONField(default=dict, null=True, blank=True)
    customer_assets = models.ManyToManyField(
        "customerassets.CustomerAsset",
        through="ReferencePageCustomerAsset",
    )
    objects = ReferencePageQuerySet.as_manager()

    _safedelete_policy = SOFT_DELETE_CASCADE

    class Meta:
        verbose_name = _("reference page")
        verbose_name_plural = _("reference pages")

    def share_by_email(self, email):
        pass

    def __repr__(self):
        """repr() for customer object."""
        return f"<ReferencePage: {self.external_id} - {self.name}>"

    def update_insights(self):
        """Update page views for a particular reference page."""
        # TODO: can this be done in a better way?
        self.insights.page_views += 1
        self.insights.save(update_fields=["page_views"])

    def create_notifications(self):
        self.notifications.create(reference_page=self.external_id)

    __str__ = __repr__


class ReferencePageCustomerAsset(BaseModel):
    reference_page = models.ForeignKey(
        "referencepages.ReferencePage",
        on_delete=models.CASCADE,
    )
    customer_asset = models.ForeignKey(
        "customerassets.CustomerAsset",
        on_delete=models.CASCADE,
    )
    sort_order = models.PositiveSmallIntegerField()
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="reference_page_ca_created",
        help_text=_("User who created this Reference Page"),
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="referencepage_ca_updated",
        help_text=_("User who updated this Reference Page."),
    )

    _safedelete_policy = HARD_DELETE

    objects = ReferencePageCustomerAssetQuerySet.as_manager()

    def delete(self, force_policy=None, **kwargs):
        force_policy = self._safedelete_policy
        super(ReferencePageCustomerAsset, self).delete(force_policy, **kwargs)

    class Meta:
        verbose_name = _("reference page customer asset")
        verbose_name_plural = _("reference page customer assets")

    def __repr__(self):
        """repr() for customer object."""
        return f"<ReferencePageCustomerAsset: - {self.external_id} - {self.sort_order}>"

    __str__ = __repr__


class Insights(BaseModel):
    reference_page = models.OneToOneField(
        "referencepages.ReferencePage",
        on_delete=models.CASCADE,
        help_text=_("ReferencePage these insights belong to"),
        related_name="insights",
    )
    downloads = models.IntegerField(default=0)
    page_views = models.IntegerField(default=0)

    class Meta:
        verbose_name = _("reference page insight")
        verbose_name_plural = _("reference page insights")

    def __repr__(self):
        """repr() for Insights object."""
        return f"<ReferencePageInsight: - {self.reference_page.external_id}>"

    __str__ = __repr__


class Lead(BaseModel):
    reference_page = models.OneToOneField(
        "referencepages.ReferencePage",
        on_delete=models.CASCADE,
        help_text=_("ReferencePage this lead belongs to"),
        related_name="lead",
    )
    first_name = models.CharField(max_length=255, null=True, blank=True)
    last_name = models.CharField(max_length=255, null=True, blank=True)
    avatar = models.ImageField(
        upload_to=lead_image_path,
        blank=True,
        null=True,
        validators=[validate_image_file_extension],
    )

    email = models.EmailField(_("email address"))
    phone_number = PhoneNumberField(blank=True)

    class Meta:
        verbose_name = _("lead")
        verbose_name_plural = _("leads")

    def __repr__(self):
        """repr() for customer object."""
        return f"<Lead: {self.full_name} - {self.external_id}>"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip().capitalize()

    __str__ = __repr__
