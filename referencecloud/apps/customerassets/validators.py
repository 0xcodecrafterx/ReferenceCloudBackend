from collections import defaultdict, namedtuple

from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext as _

from rest_framework.exceptions import ValidationError as APIValidationError


def validate_video_asset(video_file, video_url, exc_class=DjangoValidationError):
    """
    Validates that either of video file or video url is present.
    :param video_file: Video file
    :param video_url: Video url
    :param exc_class:
    :return:
    """
    video_asset = namedtuple("video_asset", "is_valid errors")
    video_asset.is_valid = True
    video_asset.errors = defaultdict(list)

    if video_url and video_file:
        error_message = _("Either of video file or video url are needed.")
        video_asset.errors["video_file"].append(error_message)
        video_asset.errors["video_url"].append(error_message)

    if video_asset.errors:
        video_asset.is_valid = False
        raise exc_class(video_asset.errors)


# Class-based validators are used in the Rest API, because it needs to raise
# its own ValidationException. Otherwise, it coerces the dictionary key
# showing the field that is erroneous into NON_FIELD_ERRORS.
class VideoAssetValidator(object):
    """Validate Video asset type."""

    def __call__(self, attrs):
        """Must override for validator to execute."""
        video_file = attrs.get("video_file", None)
        video_url = attrs.get("video_url", None)

        validate_video_asset(
            video_file=video_file, video_url=video_url, exc_class=APIValidationError
        )
