import os
import uuid

from django.conf import settings

import magic
from rest_framework import serializers
import fitz
import io
from PIL import Image


def asset_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.COMPANY_ASSETS_BASE_PATH
    return f"{file_path}/{instance.asset_type}/{instance.external_id}/{uuid.uuid4().hex}{file_extension}"


def logo_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.LOGO_ASSETS_BASE_PATH
    return f"{file_path}/{instance.id}/{uuid.uuid4().hex}{file_extension}"


def case_study_file_path(instance, filename):
    _, file_extension = os.path.splitext(filename)
    file_path = settings.CASE_STUDY_ASSETS_BASE_PATH
    return f"{file_path}/{instance.id}/{uuid.uuid4().hex}{file_extension}"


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
        CustomerAsset.AssetType.CASE_STUDY.value: ["application/pdf"],
        CustomerAsset.AssetType.LOGO.value: ["image/png", "image/jpg"],
        CustomerAsset.AssetType.TESTIMONIAL.value: ["pdf"],
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: ["mp4"],
        CustomerAsset.AssetType.USER_REVIEW.value: [""],
    }.get(asset_type, "")


def get_asset_type_allowed_size(asset_type):
    from .models import CustomerAsset

    # TODO: metion size in MB's
    return {
        CustomerAsset.AssetType.CASE_STUDY.value: 1000000,
        CustomerAsset.AssetType.LOGO.value: 2000000,
        CustomerAsset.AssetType.TESTIMONIAL.value: 20000,
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: 20000,
        CustomerAsset.AssetType.USER_REVIEW.value: 20000,
    }.get(asset_type, "")


def parse_pdf(pdf_file):
    """
    Parse a pdf file and return the first image from it.
    """
    pdf_file = fitz.open(pdf_file)

    for page_index in range(len(pdf_file)):
        # get the page itself
        page = pdf_file[page_index]

        for image_index, img in enumerate(page.getImageList(), start=1):
            # get the XREF of the image
            xref = img[0]
            # extract the image bytes
            base_image = pdf_file.extractImage(xref)
            image_bytes = base_image["image"]
            # get the image extension
            image_ext = base_image["ext"]
            # load it to PIL
            image = Image.open(io.BytesIO(image_bytes))
            # save it to local disk
            image.save(open(f"image{page_index + 1}_{image_index}.{image_ext}", "wb"))
