from django.dispatch import receiver

from .signals import asset_attach_detach


@receiver(asset_attach_detach)
def asset_attached_detached(sender, **kwargs):
    reference_page = kwargs['reference_page']
    sorted_assets = reference_page.referencepagecustomerasset_set.all().order_by(
        "sort_order"
    )
    for index, asset in enumerate(sorted_assets, 1):
        asset.sort_order = index
        asset.save(update_fields=["sort_order"])
