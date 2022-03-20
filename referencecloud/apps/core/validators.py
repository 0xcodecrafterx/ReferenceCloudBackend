import os

from django.core.exceptions import ValidationError

import magic


class ImageValidator(object):
    def __init__(
        self, extension="jpeg", mime_type="image/jpeg", size=(1024 * 1024) * 5
    ):
        self.ALLOWED_EXTENSIONS = extension
        self.ALLOWED_MIME_TYPES = mime_type
        self.ALLOWED_SIZE = size

    def __call__(self, file):
        ext = os.path.splitext(file.name.lower())[1]
        if ext not in self.ALLOWED_AVATAR_EXTENSIONS:
            message = "Files with `%s` extension is not supported" % (ext)
            raise ValidationError(message)
        mime_type = magic.from_buffer(file.read(), mime=True)
        if mime_type not in self.ALLOWED_AVATAR_IMAGE_TYPES:
            message = "%s is not supported" % file.content_type
            raise ValidationError(message)
        if file.size > self.DOCUMENT_MAX_SIZE:
            message = "The size of file should be less than {} MB".format(
                self.DOCUMENT_MAX_SIZE // (1024 * 1024)
            )
            raise ValidationError(message)
