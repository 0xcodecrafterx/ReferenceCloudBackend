from storages.backends.s3boto3 import S3Boto3Storage, S3ManifestStaticStorage


class PublicMediaStorage(S3Boto3Storage):
    bucket_name = "referencecloud"
    location = "media"  # store files under directory `media/` in bucket `my-app-bucket`


class PrivateMediaStorage(S3Boto3Storage):
    bucket_name = "referencecloud"
    location = "private_media"  # store files under directory `media/` in bucket `my-app-bucket`


class StaticStorage(S3ManifestStaticStorage):
    bucket_name = "referencecloud_static"
    location = "static"
