from django.db import models
from django.utils.translation import gettext as _
from django.conf import settings

from referencecloud.apps.core.models import BaseModel
from .managers import CustomerAssetManager
from .utils import asset_file_path, thumbnail_file_path

# Create your models here.


class CustomerAsset(BaseModel):

    class AssetType(models.IntegerChoices):
        CASE_STUDY = 1 , _("Case Study")
        LOGOS = 2 , _("Logo")
        TESTIMONIAL = 3 , _("Testimonial")
        CUSTOMER_VIDEO = 4 , _( "Customer Video")
        USER_REVIEW = 5, _("User Review")

    company = models.ForeignKey(
        "company.Company",
        null=True,
        blank=True,
        help_text=_("Company to which this asset belongs"),
        on_delete=models.PROTECT,
        related_name=_("company_assets"),
        # when company delete we do not want to delete all its assets
    )
    asset_type = models.PositiveSmallIntegerField(
        choices=AssetType.choices,
        help_text=_("Asset type for this asset i.e Logo or User Review etc."),
    )

    title = models.CharField(
        max_length=300,
        help_text=_("Title for this asset"),
        default=''
    )
    company_size = models.CharField(
        max_length=20,
        help_text=_("Company size for this asset"),
    )
    company_industry = models.CharField(
        max_length=1000,
        help_text=_("Company Industry tag for this asset, comma separated value"),
    )

    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.PROTECT,
        related_name="customer_assets",
        help_text=_("Customer to which this asset belongs"),
    )

    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="asset_uploaded",
        help_text=_("User who uploaded this asset"),
    )

    asset_file = models.FileField(
        upload_to=asset_file_path
    )

    objects = CustomerAssetManager()

    class Meta:
        verbose_name = _("company")
        verbose_name_plural = _("companies")
        db_table = "customer_asset"

    @property
    def created_date(self):
        return self.created_at.strftime(settings.CUSTOM_DATE_FORMAT)

    @property
    def created_time(self):
        return self.created_at.strftime(settings.CUSTOM_TIME_FORMAT)

    def __repr__(self):
        """repr() for class object."""
        return f"<Customer Asset: {self.customer} - {self.company}>"

    __str__ = __repr__


class AssetThumbnails(BaseModel):

    customerasset = models.ForeignKey(
        CustomerAsset,
        on_delete=models.PROTECT,
        help_text=_("Customer Asset this thumbnail belong to"),
        related_name="thumbnails"
    )

    file = models.FileField(
        upload_to=thumbnail_file_path,
        null=True
    )

    class Meta:
        verbose_name = _("Asset Thumbail")
        verbose_name_plural = _("Asset Thumbails")
        db_table = "asset_thumbnail"


    def __repr__(self):
        """repr() for class object."""
        return f"<Customer Asset thumbnail: {self.customerasset}>"

    __str__ = __repr__

