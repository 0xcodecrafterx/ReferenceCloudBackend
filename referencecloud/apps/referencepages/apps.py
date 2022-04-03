from django.apps import AppConfig


class ReferencepagesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "referencecloud.apps.referencepages"

    def ready(self):
        from referencecloud.apps.referencepages import receivers
