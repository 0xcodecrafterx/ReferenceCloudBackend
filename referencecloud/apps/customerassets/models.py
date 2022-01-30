from django.db import models
from django.utils.translation import gettext as _

from referencecloud.apps.core.models import BaseModel

from .managers import CustomerAssetManager
from .utils import asset_file_path, validate_asset_type_file

# Create your models here.


class CustomerAsset(BaseModel):

    class AssetType(models.IntegerChoices):
        CASE_STUDY_ASSET = 1 , _("Case Study")
        LOGOS_ASSET = 2 , _("Logo")
        TESTIMONIAL_ASSET = 3 , _("Testimonial")
        CUSTOMER_VIDEO_ASSET = 4 , _("User Review")
        USER_REVIEW_ASSET = 5, _("Customer Video")

    company = models.ForeignKey(
        "company.Company",
        null=True,
        blank=True,
        help_text=_("Company this customer is associated with."),
        on_delete=models.PROTECT,
        related_name=_("customer_asset"),
        # when company delete we do not want to delete all its assets
    )
    asset_type = models.PositiveSmallIntegerField(
        choices=AssetType.choices,
        help_text=_("Asset type for this asset i.e Logo or User Review etc."),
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
        related_name="customer_asset",
        help_text=_("Customer for whic this asset belongs to"),
    )

    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="asset_uploaded",
        help_text=_("User who uploaded this asset"),
    )

    asset_file = models.FileField(
        upload_to=asset_file_path,
        validators=[validate_asset_type_file],
    )

    objects = CustomerAssetManager()

    class Meta:
        verbose_name = _("company")
        verbose_name_plural = _("companies")
        db_table = "customer_asset"
