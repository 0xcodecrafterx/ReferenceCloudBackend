import os
import uuid

from django.conf import settings


def asset_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.COMPANY_ASSETS_BASE_PATH
    return f"{file_path}/{instance.asset_type}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"


def validate_asset_type_file(instance):
    pass
