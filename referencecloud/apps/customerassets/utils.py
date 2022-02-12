import os
import uuid

from django.conf import settings

import magic
from rest_framework import serializers


def asset_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.COMPANY_ASSETS_BASE_PATH
    return f"{file_path}/{instance.asset_type}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"


def logo_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.LOGO_ASSETS_BASE_PATH
    return f"{file_path}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"


def case_study_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.CASE_STUDY_ASSETS_BASE_PATH
    return f"{file_path}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"


class AssetTypeValidator:
    def __init__(self, asset_type):
        self.ALLOWED_EXTENSIONS = get_asset_type_allowed_extension(asset_type)
        self.ALLOWED_MIME_TYPES = get_asset_type_allowed_mimetype(asset_type)
        self.ALLOWED_SIZE = get_asset_type_allowed_size(asset_type)

    def __call__(self, file):
        ext = os.path.splitext(file.name.lower())[1]
        if ext not in self.ALLOWED_EXTENSIONS:
            message = "Files with `%s` extension is not supported" % (ext)
            raise serializers.ValidationError(message)
        mime_type = magic.from_buffer(file.read(), mime=True)
        if mime_type not in self.ALLOWED_MIME_TYPES:
            message = "%s is not supported" % file.content_type
            raise serializers.ValidationError(message)
        if file.size > self.ALLOWED_SIZE:
            message = "The size of file should be less than {} MB".format(
                self.ALLOWED_SIZE // (1024 * 1024)
            )
            raise serializers.ValidationError(message)


def get_asset_type_allowed_extension(asset_type):
    from .models import CustomerAsset

    return {
        CustomerAsset.AssetType.CASE_STUDY.value: [".pdf"],
        CustomerAsset.AssetType.LOGO.value: [".jpg", ".png"],
        CustomerAsset.AssetType.TESTIMONIAL.value: ["pdf"],
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: ["mp4"],
        CustomerAsset.AssetType.USER_REVIEW.value: [""],
    }.get(asset_type, "")


def get_asset_type_allowed_mimetype(asset_type):
    from .models import CustomerAsset

    # TODO: move the mime type to constants
    return {
        CustomerAsset.AssetType.CASE_STUDY.value: ["pdf"],
        CustomerAsset.AssetType.LOGO.value: ["image/png", "image/jpg"],
        CustomerAsset.AssetType.TESTIMONIAL.value: ["pdf"],
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: ["mp4"],
        CustomerAsset.AssetType.USER_REVIEW.value: [""],
    }.get(asset_type, "")


def get_asset_type_allowed_size(asset_type):
    from .models import CustomerAsset

    # TODO: metion size in MB's
    return {
        CustomerAsset.AssetType.CASE_STUDY.value: 100000,
        CustomerAsset.AssetType.LOGO.value: 2000000,
        CustomerAsset.AssetType.TESTIMONIAL.value: 20000,
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: 20000,
        CustomerAsset.AssetType.USER_REVIEW.value: 20000,
    }.get(asset_type, "")
