import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.validators import validate_image_file_extension
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from phonenumber_field.modelfields import PhoneNumberField
from safedelete.models import SafeDeleteModel

from .managers import CustomUserManager
from .utils import user_image_path


class User(AbstractBaseUser, SafeDeleteModel, PermissionsMixin):
    class UserGroups(models.TextChoices):
        ADMIN = "A", _("Admin")
        MANAGER = "M", _("Manager")
        USER = "U", _("User")

    class UserRole(models.TextChoices):
        MARKETING = "Marketing", _("MARKETING")
        SALES = "Sales", _("SALES")

    class ProviderTypes(models.TextChoices):
        REFERENCECLOUD = "Referencecloud", _("REFERENCECLOUD")
        GOOGLE = "Google", _("GOOGLE")
        FACEBOOK = "Facebook", _("FACEBOOK")
        TWITTER = "Twitter", _("TWITTER")
        LINKEDIN = "Linkedin", _("LINKEDIN")

    username_validator = UnicodeUsernameValidator()

    username = models.CharField(
        _("username"),
        max_length=150,
        help_text=_(
            "Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only."
        ),
        validators=[username_validator],
        error_messages={
            "unique": _("A user with that username already exists."),
        },
        null=True,
        blank=True,
    )
    external_id = models.UUIDField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Can use this field for external communication."),
    )
    first_name = models.CharField(_("first name"), max_length=150, blank=True)
    last_name = models.CharField(_("last name"), max_length=150, blank=True)
    email = models.EmailField(_("email address"), unique=True)
    phone_number = PhoneNumberField(blank=True)
    provider_user_id = models.CharField(max_length=255, null=True, blank=True)
    provider_type = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        choices=ProviderTypes.choices,
        default=ProviderTypes.REFERENCECLOUD,
    )
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into this admin site."),
    )
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_(
            "Designates whether this user should be treated as active. "
            "Unselect this instead of deleting accounts."
        ),
    )
    role = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        choices=UserRole.choices,
        default=UserRole.MARKETING,
    )
    date_joined = models.DateTimeField(_("date joined"), default=timezone.now)
    updated_at = models.DateTimeField(
        null=True, blank=True, help_text=_("The time this user instance was updated.")
    )
    profile_picture = models.ImageField(
        upload_to=user_image_path,
        blank=True,
        null=True,
        validators=[validate_image_file_extension],
    )
    # note this can be null in case it's a django admin/staff user
    company = models.ForeignKey(
        "company.Company",
        null=True,
        blank=True,
        help_text=_("Company this user is associated with."),
        on_delete=models.CASCADE,
        # we'd want to delete the related users when a company is deleted
    )
    deleted_on = models.DateTimeField(
        editable=False,
        help_text=_("The time this user was deleted."),
        null=True,
        blank=True,
    )
    updated_by = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        help_text=_("User who updated this user."),
        on_delete=models.CASCADE,
    )
    is_profile_complete = models.BooleanField(default=False)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email

    @property
    def is_company_creator(self):
        company_creator_id = (
            self.company.user_set.values_list("id", flat=True).order_by("id").first()
        )
        return self.id == company_creator_id

    def clean(self, *args, **kwargs):
        """Override clean method for custom validation/cleaning of fields."""
        super().clean(*args, **kwargs)
        self.email = self.__class__.objects.normalize_email(self.email)

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = f"{self.first_name} {self.last_name}"
        return full_name.strip()

    def save(self, *args, **kwargs):
        """Override save method for custom validation/cleaning of fields."""
        # if deleting an object (we soft delete, so its essentially a save)
        # do not validate them, just save
        if not kwargs.get("no_validate", False):
            self.full_clean()
        else:
            kwargs.pop("no_validate", None)
        keep_deleted = kwargs.get("keep_deleted", None)
        if keep_deleted is True:
            setattr(self, settings.CUSTOM_SAFE_DELETE_FIELD_NAME, False)
            if getattr(self, "auth_token", None):
                self.auth_token.delete()
        else:
            setattr(self, settings.CUSTOM_SAFE_DELETE_FIELD_NAME, True)
        # the object is being created at this point
        # datetime.now because we have USE_TZ True, and it'll always generate timezone
        # aware utc times
        if not self.pk:
            self.date_joined = timezone.now()

        self.updated_at = timezone.now()

        # we need to pop the user key from kwargs as the django model save does not
        # accept additional kwargs other than defined as params
        user = kwargs.pop("user", None)
        if user:
            setattr(self, "updated_by", user)

        super().save(*args, **kwargs)
