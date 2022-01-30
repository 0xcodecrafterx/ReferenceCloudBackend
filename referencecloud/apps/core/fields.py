from rest_framework import serializers


class CurrentCompanyDefault(serializers.CurrentUserDefault):
    """CurrentCompanyDefault.

    Returns the company instance of the current authenticated user.
    """

    def __call__(self, serializer_field):
        return serializer_field.context["request"].user.company
