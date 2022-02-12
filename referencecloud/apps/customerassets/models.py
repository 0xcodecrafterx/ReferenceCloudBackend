from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext as _

from referencecloud.apps.company.models import Company
from referencecloud.apps.core.models import BaseModel

from .managers import CustomerAssetManager
from .utils import casestudy_file_path, logo_file_path


class CustomerAsset(BaseModel):
    class AssetType(models.IntegerChoices):
        CASE_STUDY = 1, _("Case Study")
        LOGOS = 2, _("Logo")
        TESTIMONIAL = 3, _("Testimonial")
        CUSTOMER_VIDEO = 4, _("Customer Video")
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
    title = models.CharField(
        max_length=255,
        help_text=_("Title for the Asset"),
        null=True,
        blank=True
    )
    asset_type = models.PositiveSmallIntegerField(
        choices=AssetType.choices,
        help_text=_("Asset type for this asset i.e Logo or User Review etc."),
    )
    company_size = models.CharField(
        max_length=4,
        choices=Company.Size.choices,
        help_text=_("Company size for this asset"),
        null=True,
        blank=True
    )
    company_industry = ArrayField(
        models.PositiveIntegerField(
            choices=Company.Industry.choices,
            help_text=_("Which industry do you belong to?"),
            default=0
        ),
        size=20,  # 20 industry relations at max?
        help_text=_("Company industries this asset is related to"),
        blank=True,
        default=list
    )
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.PROTECT,
        related_name="customer_assets",
        help_text=_("Customer to which this asset belongs"),
        null=True,
        blank=True
    )
    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="asset_uploaded",
        help_text=_("User who uploaded this asset"),
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        related_name="assets_updated",
        on_delete=models.PROTECT,
        help_text=_("User who updated/deleted this asset"),
    )

    objects = CustomerAssetManager()

    class Meta:
        verbose_name = _("customer asset")
        verbose_name_plural = _("customer assets")
        db_table = "customer_asset"

    @property
    def created_date(self):
        return self.created_at.strftime(settings.CUSTOM_DATE_FORMAT)

    @property
    def created_time(self):
        return self.created_at.strftime(settings.CUSTOM_TIME_FORMAT)

    def __repr__(self):
        """repr() for customer asset object."""
        return f"<CustomerAsset: {self.id} - {self.asset_type}>"

    __str__ = __repr__

    def delete(self, user):
        """Soft delete customer asset and related objects."""
        self.is_active = False
        self.updated_at = timezone.now()
        self.updated_by = user
        self.save()

    @classmethod
    def get_asset_model(cls, asset_type):
        if asset_type == cls.AssetType.CASE_STUDY:
            return CaseStudy
        elif asset_type == cls.AssetType.LOGOS:
            return Logo
        elif asset_type == cls.AssetType.TESTIMONIAL:
            return Testimonial
        elif asset_type == cls.AssetType.CUSTOMER_VIDEO:
            return Video
        elif asset_type == cls.AssetType.USER_REVIEW:
            return Testimonial


class CaseStudy(BaseModel):
    customerasset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.PROTECT,
        help_text=_("Customer Asset this case study belongs to"),
        related_name="casestudy"
    )

    asset_file = models.FileField(upload_to=casestudy_file_path)


class Logo(BaseModel):
    customerasset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.PROTECT,
        help_text=_("Customer Asset this Logo belongs to"),
        related_name="logo"
    )

    logo_file = models.FileField(upload_to=logo_file_path)


class Video(BaseModel):
    customerasset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.PROTECT,
        help_text=_("Customer Asset this video belongs to"),
        related_name="video"
    )
    video_url = models.URLField(max_length=200)


class Testimonial(BaseModel):
    customerasset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.PROTECT,
        help_text=_("Customer Asset this video belongs to"),
        related_name="testimonial"
    )
    # TODO


class UserReview(BaseModel):
    customerasset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.PROTECT,
        help_text=_("Customer Asset this video belongs to"),
        related_name="review"
    )
    # TODO
