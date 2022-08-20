import io
import uuid

from django.core.files.uploadedfile import InMemoryUploadedFile

import requests
from PIL import Image

from referencecloud.apps.company.models import Company


def get_company_size(company_size):
    if "+" in company_size or not "-" in company_size:
        return {value: key for key, value in Company.Size.choices}[company_size]
    splited_value = [
        num.replace(",", "") if "," in num and len(num) < 6 else num
        for num in company_size.split(" ")[0].split("-")
    ]
    size = f"{splited_value[0]}-{splited_value[1]} employees"
    return {value: key for key, value in Company.Size.choices}[size]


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
