import binascii
import os
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext as _

from rest_framework.authtoken.models import Token
from safedelete import models as safedelete_models
from safedelete.config import FIELD_NAME
from safedelete.models import SafeDeleteModel


class BaseModel(SafeDeleteModel):
    """Django base model for use as parent model."""

    # the purpose of this field is to hide object counts,
    # preventing url id crawling
    external_id = models.UUIDField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Can use this field for external communication."),
    )
    created_at = models.DateTimeField(
        editable=False, help_text=_("The time this object was created.")
    )
    updated_at = models.DateTimeField(
        null=True, blank=True, help_text=_("The time this object was updated.")
    )
    is_active = models.BooleanField(
        default=True,
        help_text=_(
            "Denotes if this object is active or not. Can be used for soft deletes."
        ),
    )
    deleted_on = models.DateTimeField(
        editable=False,
        help_text=_("The time this object was deleted."),
        null=True,
        blank=True,
    )

    class Meta:
        """Meta for BaseModel."""

        abstract = True

    def __repr__(self):
        """repr() for class object."""
        raise NotImplementedError(
            "Necessary to implement __repr__/__str__ to improve "
            "readability across the codebase."
        )

    __str__ = __repr__

    def clean(self, *args, **kwargs):
        """Override clean method for custom validation/cleaning of fields."""
        super(BaseModel, self).clean(*args, **kwargs)

    def save(self, *args, **kwargs):
        """Override save method for custom validation/cleaning of fields."""
        # if deleting an object (we soft delete, so its essentially a save)
        # do not validate them, just save
        keep_deleted = kwargs.get("keep_deleted", None)
        if keep_deleted is True:
            setattr(self, settings.CUSTOM_SAFE_DELETE_FIELD_NAME, False)
        elif keep_deleted is False:
            setattr(self, settings.CUSTOM_SAFE_DELETE_FIELD_NAME, True)
        if not kwargs.get("no_validate", False):
            self.full_clean()
        else:
            kwargs.pop("no_validate")

        # the object is being created at this point
        # datetime.now because we have USE_TZ True, and it'll always generate timezone
        # aware utc times
        if not self.pk:
            self.created_at = timezone.now()

        self.updated_at = timezone.now()

        if kwargs.get("user"):
            user = kwargs.pop("user")
            print("dfsdfs", user)
            print(self)
            setattr(self, "updated_by", user)

        super(BaseModel, self).save(*args, **kwargs)
