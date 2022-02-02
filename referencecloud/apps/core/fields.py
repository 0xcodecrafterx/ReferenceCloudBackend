from rest_framework import serializers


class CurrentCompanyDefault(serializers.CurrentUserDefault):
    """CurrentCompanyDefault.

    Returns the company instance of the current authenticated user.
    """

    def __call__(self, serializer_field):
        return serializer_field.context["request"].user.company


class CustomMutlipleChoiceField(serializers.MultipleChoiceField):
    """Custom Mutliple choice field to store data as comma seperated"""

    def to_representation(self, value):
        if isinstance(value, str):
            return ",".join(
                {
                    str(self.choice_strings_to_values.get(str(item), item))
                    for item in [val.strip() for val in value.split(",")]
                }
            )
        else:
            return {
                self.choice_strings_to_values.get(str(item), item) for item in value
            }

    def to_internal_value(self, data):
        data = super(CustomMutlipleChoiceField, self).to_internal_value(data)
        return ",".join([str(item) for item in data])
