import os
import uuid

from django.conf import settings


def user_image_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    upp = settings.USER_PROFILE_BASE_PATH
    return f"{upp}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"
