import io
import os
import uuid
from urllib.parse import parse_qs, urlparse

from django import forms
from django.conf import settings
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.utils.deconstruct import deconstructible

import fitz
import magic
import requests
from pdf2image import convert_from_bytes
from PIL import Image
from rest_framework import serializers

from referencecloud.apps.core.utils import download_image


def asset_base_path(customer_asset_instance):
    # returns company/company_external_id
    return f"{settings.COMPANY_ASSETS_BASE_PATH}/{customer_asset_instance.company.external_id}/customer_assets"


def asset_file_path(instance, filename):
    # final path is company/company_external_id/case_study | logo/customer_asset_external_id/randomhex.file_extension
    _, file_extension = os.path.splitext(filename)
    ca_instance = instance.customer_asset
    base_path = f"{asset_base_path(ca_instance)}/{instance.ASSET_PATH}"
    return f"{base_path}/{ca_instance.external_id}/{uuid.uuid4().hex}{file_extension}"


@deconstructible
class AssetTypeValidator:
    def __init__(self, asset_type):
        self.ALLOWED_EXTENSIONS = get_asset_type_allowed_extension(asset_type)
        self.ALLOWED_MIME_TYPES = get_asset_type_allowed_mimetype(asset_type)
        self.ALLOWED_SIZE = get_asset_type_allowed_size(asset_type)

    def __call__(self, file):
        ext = os.path.splitext(file.name.lower())[1]
        if ext not in self.ALLOWED_EXTENSIONS:
            message = "Files with `%s` extension is not supported" % (ext)
            raise forms.ValidationError(message) or serializers.ValidationError(message)
        mime_type = magic.from_buffer(file.read(), mime=True)
        if mime_type not in self.ALLOWED_MIME_TYPES:
            message = "File is not supported"
            raise forms.ValidationError(message) or serializers.ValidationError(message)
        if file.size > self.ALLOWED_SIZE:
            message = "The size of file should be less than {} MB".format(
                self.ALLOWED_SIZE // (1024 * 1024)
            )
            raise forms.ValidationError(message) or serializers.ValidationError(message)


def get_asset_type_allowed_extension(asset_type):
    from .models import CustomerAsset

    return {
        CustomerAsset.AssetType.CASE_STUDY.value: [".pdf"],
        CustomerAsset.AssetType.LOGO.value: [".jpg", ".png", ".jpeg"],
        CustomerAsset.AssetType.TESTIMONIAL.value: [".pdf"],
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: [".mp4"],
        CustomerAsset.AssetType.USER_REVIEW.value: [""],
    }.get(asset_type, "")


def get_asset_type_allowed_mimetype(asset_type):
    from .models import CustomerAsset

    # TODO: move the mime type to constants
    return {
        CustomerAsset.AssetType.CASE_STUDY.value: ["application/pdf"],
        CustomerAsset.AssetType.LOGO.value: ["image/png", "image/jpg", "image/jpeg"],
        CustomerAsset.AssetType.TESTIMONIAL.value: ["pdf"],
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: ["video/mp4"],
        CustomerAsset.AssetType.USER_REVIEW.value: [""],
    }.get(asset_type, "")


def get_asset_type_allowed_size(asset_type):
    from .models import CustomerAsset

    return {
        CustomerAsset.AssetType.CASE_STUDY.value: (1024 * 1024) * 5,  # 5MB
        CustomerAsset.AssetType.LOGO.value: (1024 * 1024) * 5,
        CustomerAsset.AssetType.TESTIMONIAL.value: (1024 * 1024) * 5,
        CustomerAsset.AssetType.CUSTOMER_VIDEO.value: (1024 * 1024) * 5,
        CustomerAsset.AssetType.USER_REVIEW.value: (1024 * 1024) * 5,
    }.get(asset_type, "")


def parse_pdf(pdf_file, in_memory=False):
    """
    Parse a pdf file and return the first image from it.
    """
    if in_memory:
        pdf_file.seek(0)
        stream = io.BytesIO(pdf_file.read())
        pdf_file = fitz.open(stream=stream, filetype="pdf")
    else:
        pdf_file = fitz.open(pdf_file)

    for page_index in range(len(pdf_file)):
        # get the page itself
        page = pdf_file[page_index]

        for image_index, img in enumerate(page.get_images(), start=1):
            # get the XREF of the image
            xref = img[0]
            # extract the image bytes
            base_image = pdf_file.extract_image(xref)
            image_bytes = base_image["image"]
            # get the image extension
            image_ext = base_image["ext"]
            # load it to PIL
            image = Image.open(io.BytesIO(image_bytes))
            bytes_io = io.BytesIO()
            image.save(bytes_io, format=f"{image_ext}")
            image_file = InMemoryUploadedFile(
                file=bytes_io,
                field_name=None,
                name=f"{str(uuid.uuid4())}.{image_ext}",
                content_type=f"image/{image_ext}",
                size=bytes_io.getbuffer().nbytes,
                charset=None,
            )

            return image_file


def first_page_as_thumbnail(pdf_file):
    """
    Read a pdf file and return the first page as image from it.
    """
    try:
        pages = convert_from_bytes(pdf_file.read(), 200, fmt="jpeg")
    except Exception as e:
        print("Unable to convert pdf file")
        # should we raise here and propagate this error to the caller?
        return

    if pages:
        first_page_image = pages[0]
        image_ext = "jpeg"
        image = Image.open(first_page_image.fp)
        bytes_io = io.BytesIO()
        image.save(bytes_io, format=f"{image_ext}")
        image_file = InMemoryUploadedFile(
            file=bytes_io,
            field_name=None,
            name=f"{str(uuid.uuid4())}.{image_ext}",
            content_type=f"image/{image_ext}",
            size=bytes_io.getbuffer().nbytes,
            charset=None,
        )

        return image_file


def get_yt_video_id(video_url):
    """
    Examples:
    - http://youtu.be/SA2iWivDJiE
    - http://www.youtube.com/watch?v=_oPAwA_Udwc&feature=feedu
    - http://www.youtube.com/embed/SA2iWivDJiE
    - http://www.youtube.com/v/SA2iWivDJiE?version=3&amp;hl=en_US
    """
    query = urlparse(video_url)
    if query.hostname == "youtu.be":
        return query.path[1:]
    if query.hostname in ("www.youtube.com", "youtube.com"):
        if query.path == "/watch":
            p = parse_qs(query.query)
            return p["v"][0]
        if query.path[:7] == "/embed/":
            return query.path.split("/")[2]
        if query.path[:3] == "/v/":
            return query.path.split("/")[2]
    # fail?
    return None


def get_vimeo_video_id(video_url):
    """
    Examples:
    - http://youtu.be/SA2iWivDJiE
    """
    query = urlparse(video_url)
    if query.hostname == "vimeo.com":
        return query.path.lstrip("/")

    # fail?
    return None


def get_vimeo_thumbnail_url(thumbnail_data_url: str):
    """
    Gets vimeo thumbnail url.
    :param thumbnail_data_url:
    :return:
    """
    response = requests.get(thumbnail_data_url)
    return response.json()[0].get("thumbnail_large")


def fetch_video_thumbnail(video_asset):
    """
    Fetch video thumbnail basis video type
    :param video_asset:
    :return:
    """
    if video_asset.video_type == video_asset.__class__.VideoType.YOUTUBE:
        thumbnail_url = video_asset.yt_thumbnail_url()
        return download_image(thumbnail_url)

    if video_asset.video_type == video_asset.__class__.VideoType.VIMEO:
        thumbnail_data_url = video_asset.vimeo_thumbnail_data_url()
        thumbnail_url = get_vimeo_thumbnail_url(thumbnail_data_url)
        return download_image(thumbnail_url)
