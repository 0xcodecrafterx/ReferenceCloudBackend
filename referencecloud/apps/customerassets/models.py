import uuid

from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.core.files.storage import default_storage
from django.db import models
from django.utils.translation import gettext as _

from referencecloud.apps.core.models import BaseModel

from ..core.utils import FileValidator
from .queryset import CustomerAssetQuerySet, LogoQuerySet, ThumbnailQuerySet
from .utils import (
    asset_file_path,
    fetch_video_thumbnail,
    first_page_as_thumbnail,
    get_asset_type_allowed_extension,
    get_asset_type_allowed_mimetype,
    get_asset_type_allowed_size,
    get_vimeo_video_id,
    get_yt_video_id,
    parse_pdf,
)
from .validators import validate_video_asset


class CustomerAsset(BaseModel):
    class AssetType(models.IntegerChoices):
        CASE_STUDY = 1, _("Case Study")
        LOGO = 2, _("Logo")
        TESTIMONIAL = 3, _("Testimonial")
        CUSTOMER_VIDEO = 4, _("Customer Video")
        USER_REVIEW = 5, _("User Review")

    company = models.ForeignKey(
        "company.Company",
        null=True,
        blank=True,
        help_text=_("Company to which this asset belongs"),
        on_delete=models.CASCADE,
        related_name=_("company_assets"),
        # do not delete assets when company is deleted, mark them is_active=False
    )
    title = models.CharField(
        max_length=255, help_text=_("Title for the Asset"), null=True, blank=True
    )
    asset_type = models.PositiveSmallIntegerField(
        choices=AssetType.choices,
        help_text=_("Asset type for this asset i.e Logo or User Review etc."),
    )

    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.CASCADE,
        related_name="customer_assets",
        help_text=_("Customer to which this asset belongs"),
        null=True,
        blank=True,
    )
    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="assets_uploaded",
        help_text=_("User who uploaded this asset"),
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        related_name="assets_updated",
        on_delete=models.CASCADE,
        help_text=_("User who updated/deleted this asset"),
    )

    tags = ArrayField(
        models.CharField(
            max_length=64, help_text=_("Single string tag for this customer asset")
        ),
        size=24,  # 24 tags at max
        help_text=_("Comma separated string tags for this customer asset"),
        blank=True,
        default=list,
    )

    objects = CustomerAssetQuerySet.as_manager()

    class Meta:
        verbose_name = _("customer asset")
        verbose_name_plural = _("customer assets")
        db_table = "customer_asset"

    @property
    def created_date(self):
        return self.created_at.strftime(settings.CUSTOM_DATE_FORMAT)

    @property
    def company_name(self):
        return self.company.name

    @property
    def company_size(self):
        return self.company.get_size_display()

    @property
    def universal_id(self):
        return self.company.universal_id

    @property
    def company_industry(self):
        return self.company.industry.name

    @property
    def created_time(self):
        return self.created_at.strftime(settings.CUSTOM_TIME_FORMAT)

    def create_asset_type_instance(self, asset_data, is_default=None):
        if self.asset_type == CustomerAsset.AssetType.LOGO:
            logos = []
            for logo_data in asset_data:
                logo_data.update({"customer_asset": self})
                logo = Logo.objects.create(**logo_data)
                logos.append(logo)
            return logos
        else:
            asset_type_model_cls = CustomerAsset.get_asset_model(self.asset_type)
            asset_data.update({"customer_asset": self})
            asset_type_model_cls.objects.create(**asset_data)

    def update_asset_type_instance(self, asset_data, logo_id=None):
        # Do not update for logo and case study , beacuse both have only files.
        if self.asset_type not in [
            CustomerAsset.AssetType.LOGO,
            CustomerAsset.AssetType.CASE_STUDY,
            CustomerAsset.AssetType.CUSTOMER_VIDEO,
        ]:
            self.update_common_data(asset_data)
        else:
            asset_type_field = self.get_asset_model(
                self.asset_type
            ).customer_asset.field.related_query_name()
            if asset_type_field == "logo":
                update_method = getattr(
                    self, f"update_{asset_type_field}_instance", None
                )
                if logo_id:
                    update_method(asset_data, logo_id)
            else:
                update_method = getattr(
                    self, f"update_{asset_type_field}_instance", None
                )
                if update_method:
                    update_method(asset_data)

    def update_common_data(self, asset_data):
        asset_data_instance = self.get_asset_instance()
        if not asset_data.get("display_logo", None):
            asset_data["display_logo"] = None
        for key, val in asset_data.items():
            setattr(asset_data_instance, key, val)
            asset_data_instance.save()

    def update_video_instance(self, asset_data):
        asset_data_instance = self.get_asset_instance()
        if "video_url" in asset_data:
            asset_data_instance.delete_video_file()
        elif "video_file" in asset_data:
            asset_data["video_url"] = None
        self.update_common_data(asset_data)

    def update_logo_instance(self, asset_data, logo_id=None):
        instance = self.logo.filter(external_id=logo_id)
        if instance:
            filename = str(asset_data[0]["logo_file"])
            instance.update(logo_file=asset_file_path(instance.first(), filename))

    def __repr__(self):
        """repr() for customer asset object."""
        return f"<CustomerAsset: {self.id} - {self.get_asset_type_display()}>"

    __str__ = __repr__

    @classmethod
    def get_asset_model(cls, asset_type):
        match asset_type:
            case cls.AssetType.CASE_STUDY:
                return CaseStudy
            case cls.AssetType.LOGO:
                return Logo
            case cls.AssetType.TESTIMONIAL:
                return Testimonial
            case cls.AssetType.CUSTOMER_VIDEO:
                return Video
            case cls.AssetType.USER_REVIEW:
                return UserReview
            case _:
                raise NotImplementedError

    def get_asset_instance(self):
        match self.asset_type:
            case self.__class__.AssetType.CASE_STUDY:
                return self.case_study
            case self.__class__.AssetType.LOGO:
                return self.logo.all()
            case self.__class__.AssetType.TESTIMONIAL:
                return self.testimonial
            case self.__class__.AssetType.CUSTOMER_VIDEO:
                return self.video
            case self.__class__.AssetType.USER_REVIEW:
                return self.user_review
            case _:
                raise NotImplementedError

    def generate_thumbnails(self):
        # we only generate thumbnails for case study at the moment
        if self.asset_type == CustomerAsset.AssetType.CASE_STUDY:
            self.generate_case_study_thumbnails()

        if self.asset_type == CustomerAsset.AssetType.CUSTOMER_VIDEO:
            self.generate_video_thumbnails()

    def generate_case_study_thumbnails(self):
        file_path = self.case_study.asset_file.name
        file = default_storage.open(file_path, "rb")
        first_page_image = first_page_as_thumbnail(file)
        # TODO: change to in_memory=settings.DEBUG once ready for production
        file = parse_pdf(file, in_memory=True)

        if first_page_image:
            Thumbnail.objects.create(customer_asset=self, file=first_page_image)

        if file:
            Thumbnail.objects.create(customer_asset=self, file=file)

    def generate_video_thumbnails(self):
        video_thumbnail = fetch_video_thumbnail(self.video)

        if video_thumbnail:
            Thumbnail.objects.create(customer_asset=self, file=video_thumbnail)


class CaseStudy(models.Model):
    ASSET_PATH = "case_study"

    customer_asset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.CASCADE,
        help_text=_("Customer Asset this case study belongs to"),
        related_name="case_study",
        limit_choices_to={"asset_type": CustomerAsset.AssetType.CASE_STUDY},
    )
    asset_file = models.FileField(
        upload_to=asset_file_path,
        max_length=512,
        help_text=_("Case study file"),
        validators=[
            FileValidator(
                allowed_extensions=get_asset_type_allowed_extension(
                    CustomerAsset.AssetType.CASE_STUDY
                ),
                allowed_mime_types=get_asset_type_allowed_mimetype(
                    CustomerAsset.AssetType.CASE_STUDY
                ),
                allowed_size=get_asset_type_allowed_size(
                    CustomerAsset.AssetType.CASE_STUDY
                ),
            )
        ],
    )

    class Meta:
        verbose_name = _("case study")
        verbose_name_plural = _("case studies")

    def __repr__(self):
        """repr() for case study object."""
        return f"<CaseStudy: {self.id} - {self.customer_asset.external_id}>"

    __str__ = __repr__


class Logo(models.Model):
    ASSET_PATH = "logo"

    external_id = models.UUIDField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Can use this field for external communication."),
    )
    customer_asset = models.ForeignKey(
        CustomerAsset,
        on_delete=models.CASCADE,
        help_text=_("Customer Asset this logo belongs to"),
        related_name="logo",
        limit_choices_to={"asset_type": CustomerAsset.AssetType.LOGO},
    )
    logo_file = models.FileField(
        upload_to=asset_file_path,
        help_text=_("Asset logo"),
        max_length=512,
        validators=[
            FileValidator(
                allowed_extensions=get_asset_type_allowed_extension(
                    CustomerAsset.AssetType.LOGO
                ),
                allowed_mime_types=get_asset_type_allowed_mimetype(
                    CustomerAsset.AssetType.LOGO
                ),
                allowed_size=get_asset_type_allowed_size(CustomerAsset.AssetType.LOGO),
            )
        ],
    )
    is_default = models.BooleanField(default=False)
    objects = LogoQuerySet.as_manager()

    class Meta:
        verbose_name = _("logo")
        verbose_name_plural = _("logos")

    def __repr__(self):
        """repr() for logo object."""
        return f"<Logo: {self.id} - {self.customer_asset.external_id}>"

    __str__ = __repr__


class Video(models.Model):
    class VideoType(models.IntegerChoices):
        YOUTUBE = 1, _("Youtube")
        VIMEO = 2, _("Vimeo")
        WISTIA = 3, _("Wistia")

    ASSET_PATH = "video"

    customer_asset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.CASCADE,
        help_text=_("Customer Asset this video belongs to"),
        related_name="video",
        limit_choices_to={"asset_type": CustomerAsset.AssetType.CUSTOMER_VIDEO},
    )
    video_url = models.URLField(
        max_length=1024,
        null=True,
        blank=True,
        help_text=_("Either video or video url are needed."),
    )
    video_file = models.FileField(
        upload_to=asset_file_path,
        help_text=_("Either video or video url are needed."),
        max_length=512,
        validators=[
            FileValidator(
                allowed_extensions=get_asset_type_allowed_extension(
                    CustomerAsset.AssetType.CUSTOMER_VIDEO
                ),
                allowed_mime_types=get_asset_type_allowed_mimetype(
                    CustomerAsset.AssetType.CUSTOMER_VIDEO
                ),
                allowed_size=get_asset_type_allowed_size(
                    CustomerAsset.AssetType.CUSTOMER_VIDEO
                ),
            )
        ],
        null=True,
        blank=True,
    )

    def delete_video_file(self):
        self.video_file.delete(save=True)

    class Meta:
        verbose_name = _("video")
        verbose_name_plural = _("videos")

    def __repr__(self):
        """repr() for video object."""
        return f"<Video: {self.id} - {self.customer_asset.external_id}>"

    __str__ = __repr__

    def clean(self):
        """Override clean for custom validation."""
        validate_video_asset(self.video_file, self.video_url)

    def yt_thumbnail_url(self):
        """
        YouTube thumbnail urls have a consistent format.
        https://stackoverflow.com/a/2068371/1310876
        We get the medium quality image from the video url
        :param video_id:
        :return: YouTube thumbnail url
        """
        video_id = get_yt_video_id(self.video_url)
        return f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg"

    def vimeo_thumbnail_data_url(self):
        """
        Vimeo video json can be downloaded from a url.
        Reference: https://github.com/ThatGuySam/vumbnail/blob/66868bda51b35d49618b33a514deeb088e39e691/helpers/get-thumbnail-url.js#L141
        :param video_id: str
        :return: Vimeo video detail url
        """
        video_id = get_vimeo_video_id(self.video_url)
        return f"{settings.VIMEO_BASE_URL}/{video_id}.json"

    @property
    def video_type(self):
        if self.__class__.VideoType.YOUTUBE.label.lower() in self.video_url:
            return self.__class__.VideoType.YOUTUBE
        elif self.__class__.VideoType.VIMEO.label.lower() in self.video_url:
            return self.__class__.VideoType.VIMEO

        return self.__class__.VideoType.WISTIA


class Testimonial(models.Model):
    ASSET_PATH = "testimonial"

    customer_asset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.CASCADE,
        help_text=_("Customer Asset this testimonial belongs to"),
        related_name="testimonial",
        limit_choices_to={"asset_type": CustomerAsset.AssetType.TESTIMONIAL},
    )
    content = models.TextField()
    reviewer = models.CharField(
        max_length=255, null=True, blank=True, help_text=_("Name of the Reviewer.")
    )
    display_logo = models.ForeignKey(
        Logo, on_delete=models.SET_NULL, null=True, blank=True
    )
    reviewer_job_title = models.CharField(
        max_length=255, null=True, blank=True, help_text=_("Reviewer Job Title.")
    )
    reviewer_image = models.URLField(
        max_length=1024, null=True, blank=True, help_text=_("Reviewer Image Url.")
    )

    class Meta:
        verbose_name = _("testimonial")
        verbose_name_plural = _("testimonials")

    def __repr__(self):
        """repr() for testimonial object."""
        return f"<Testimonial: {self.id} - {self.customer_asset.external_id}>"

    __str__ = __repr__


class UserReview(models.Model):
    class Rating(models.IntegerChoices):
        ONE_STAR = 1, _("1 Star")
        TWO_STAR = 2, _("2 Stars")
        THREE_STAR = 3, _("3 Stars")
        FOUR_STAR = 4, _("4 Stars")
        FIVE_STAR = 5, _("5 Stars")

    ASSET_PATH = "user_review"

    customer_asset = models.OneToOneField(
        CustomerAsset,
        on_delete=models.CASCADE,
        help_text=_("Customer Asset this user review belongs to"),
        related_name="user_review",
        limit_choices_to={"asset_type": CustomerAsset.AssetType.USER_REVIEW},
    )
    content = models.TextField()
    reviewer = models.CharField(
        max_length=255,
        help_text=_("Name of the Reviewer."),
        null=True,
        blank=True,
    )
    rating = models.PositiveSmallIntegerField(
        choices=Rating.choices,
        help_text=_("Rating for this User Review"),
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = _("user review")
        verbose_name_plural = _("user reviews")

    def __repr__(self):
        """repr() for user review object."""
        return f"<UserReview: {self.id} - {self.customer_asset.external_id}>"

    __str__ = __repr__


class Thumbnail(BaseModel):
    ASSET_PATH = "thumbnail"

    customer_asset = models.ForeignKey(
        CustomerAsset,
        on_delete=models.CASCADE,
        help_text=_("Customer Asset this thumbnail belongs to"),
        related_name="thumbnails",
    )
    file = models.FileField(
        upload_to=asset_file_path,
        max_length=512,
        help_text=_("Customer Asset Logo"),
    )

    objects = ThumbnailQuerySet.as_manager()

    class Meta:
        verbose_name = _("thumbnail")
        verbose_name_plural = _("thumbnails")

    def __repr__(self):
        """repr() for user review object."""
        return f"<Thumbnail: {self.id} - {self.customer_asset.external_id}>"

    __str__ = __repr__
