from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import dataclass

from src.models import Product
from src.services import calculate_collection_completion
from src.storage import PurchaseLine


_ROOM_BY_CATEGORY = {
    "数码": "我的数码仓库",
    "汽车": "我的车库",
    "房产": "我的房产馆",
    "精神服务": "我的奇怪藏品",
    "离谱商品": "我的奇怪藏品",
    "心动收藏": "心动收藏馆",
}


@dataclass(frozen=True, slots=True)
class CollectionItem:
    product: Product
    unit_price_yuan: int
    quantity: int

    @property
    def total_value_yuan(self) -> int:
        return self.unit_price_yuan * self.quantity


@dataclass(frozen=True, slots=True)
class CollectionSummary:
    item_count: int
    unique_product_count: int
    total_value_yuan: int
    completion_percent: int


def build_collection(
    purchases: tuple[PurchaseLine, ...], product_index: Mapping[str, Product]
) -> tuple[CollectionItem, ...]:
    return tuple(
        CollectionItem(
            product=product_index[purchase.product_id],
            unit_price_yuan=purchase.unit_price_yuan,
            quantity=purchase.quantity,
        )
        for purchase in purchases
        if purchase.product_id in product_index
    )


def group_collection_by_room(
    items: tuple[CollectionItem, ...],
) -> OrderedDict[str, tuple[CollectionItem, ...]]:
    grouped: OrderedDict[str, list[CollectionItem]] = OrderedDict()
    for item in items:
        room = _ROOM_BY_CATEGORY[item.product.category]
        grouped.setdefault(room, []).append(item)
    return OrderedDict((room, tuple(room_items)) for room, room_items in grouped.items())


def collection_summary(
    items: tuple[CollectionItem, ...], catalog_size: int
) -> CollectionSummary:
    return CollectionSummary(
        item_count=sum(item.quantity for item in items),
        unique_product_count=len(items),
        total_value_yuan=sum(item.total_value_yuan for item in items),
        completion_percent=calculate_collection_completion(len(items), catalog_size),
    )
