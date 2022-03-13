from typing import Dict, List

from django.conf import settings
from django.core.mail import EmailMessage


def send_email(
    recipients: List[str],
    template_id: str,
    merge_global_data: Dict = {},
    merge_data: Dict = {},
    from_email: str = None,
):
    message = EmailMessage(
        subject=None,  # use the subject in our stored template
        from_email=from_email or settings.DEFAULT_FROM_EMAIL,
        to=recipients,
    )
    message.template_id = template_id  # use this ESP stored template
    message.merge_data = merge_data
    message.merge_global_data = merge_global_data
    message.send()
