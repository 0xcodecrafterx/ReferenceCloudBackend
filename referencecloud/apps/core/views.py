from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView

from referencecloud.apps.core.models import DefaultImage
from referencecloud.apps.core.pagination import CustomPagination
from referencecloud.apps.core.serializers import DefaultImageSerializer


class DefaultThumbnailListView(APIView, CustomPagination):
    """List view for returning list of default thumbanils."""

    http_method_names = ("get",)

    def get(self, request, *args, **kwargs):
        default_images = DefaultImage.objects.filter(
            image_type=DefaultImage.ImageType.THUMBNAILS
        ).all()

        results = self.paginate_queryset(default_images, request, view=self)
        serializer = DefaultImageSerializer(results, many=True)
        return self.get_paginated_response(serializer.data)
