import io
import os
import uuid

from django import forms
from django.conf import settings
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.utils.deconstruct import deconstructible

import magic
import requests
from PIL import Image
from rest_framework import serializers


def download_image(image_url):
    data = requests.get(image_url).content
    image_ext = "jpeg"
    image = Image.open(io.BytesIO(data))
    bytes_io = io.BytesIO()
    image.save(bytes_io, format=f"{image_ext}")
    return InMemoryUploadedFile(
        file=bytes_io,
        field_name=None,
        name=f"{str(uuid.uuid4())}.{image_ext}",
        content_type=f"image/{image_ext}",
        size=bytes_io.getbuffer().nbytes,
        charset=None,
    )


@deconstructible
class FileValidator:
    def __init__(self, *args, **kwargs):
        self.allowed_extensions = kwargs.pop("allowed_extensions", None)
        self.allowed_mime_types = kwargs.pop("allowed_mime_types", None)
        self.allowed_size = kwargs.pop("allowed_size", None)

    def __call__(self, file):
        ext = os.path.splitext(file.name.lower())[1]
        if ext not in self.allowed_extensions:
            message = f"File with {ext} extension is not supported"
            raise forms.ValidationError(message) or serializers.ValidationError(message)
        mime_type = magic.from_buffer(file.read(), mime=True)
        if mime_type not in self.allowed_mime_types:
            message = "File mime type is not supported"
            raise forms.ValidationError(message) or serializers.ValidationError(message)
        if file.size > self.allowed_size:
            message = f"The size of file should be less than {(self.allowed_size // (1024 * 1024))} MB"
            raise forms.ValidationError(message) or serializers.ValidationError(message)


def default_image_file_path(instance, filename):
    # final path is default/{default_image_type_display_name}/randomhex.file_extension
    _, file_extension = os.path.splitext(filename)
    return f"{settings.DEFAULT_IMAGE_BASE_PATH}/{instance.get_image_type_display().lower()}/{uuid.uuid4().hex}{file_extension}"
