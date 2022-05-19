from django.db import models
from django.utils.translation import gettext as _

# Create your models here.
from referencecloud.apps.core.models import BaseModel


class Notification(BaseModel):
    class NotiType(models.IntegerChoices):
        Viewed = 1, _("Viewed")

    reference_page = models.ForeignKey(
        "referencepages.ReferencePage",
        on_delete=models.CASCADE,
        help_text=_("ReferencePage this notification belongs to"),
        related_name="notifications",
    )
    noti_type = models.IntegerField(default=NotiType.Viewed)
    read = models.BooleanField(default=False)
    description = models.CharField(verbose_name='Description', max_length=255, null=True, blank=True)

    def __repr__(self):
        """repr() for Insights object."""
        return f"<Notification: - {self.reference_page.external_id}>"

    __str__ = __repr__
