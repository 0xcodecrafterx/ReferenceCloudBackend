import os
import uuid

from django.conf import settings


def banner_file_path(instance, filename):
    # final path is company/company_external_id/case_study | logo/customer_asset_external_id/randomhex.file_extension
    _, file_extension = os.path.splitext(filename)
    base_path = "referefence_pages/"
    return (
        f"{base_path}/{instance.external_id}/banner/{uuid.uuid4().hex}{file_extension}"
    )


def lead_image_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    upp = settings.USER_PROFILE_BASE_PATH
    return f"{upp}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"
