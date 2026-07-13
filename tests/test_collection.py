from datetime import date

from src.catalog import list_products
from src.collection import build_collection, collection_summary, group_collection_by_room
from src.storage import PurchaseLine, SQLiteRepository


def test_collection_groups_purchases_into_rooms_and_calculates_summary() -> None:
    product_index = {product.product_id: product for product in list_products()}
    purchases = (
        PurchaseLine("digital-01", "云端降噪耳机 Max", 4_999, 2),
        PurchaseLine("relief-01", "领导的真诚道歉", 66_666, 1),
    )

    items = build_collection(purchases, product_index)
    rooms = group_collection_by_room(items)
    summary = collection_summary(items, catalog_size=len(product_index))

    assert rooms["我的数码仓库"][0].quantity == 2
    assert rooms["我的奇怪藏品"][0].product.name == "领导的真诚道歉"
    assert summary.item_count == 3
    assert summary.unique_product_count == 2
    assert summary.total_value_yuan == 76_664
    assert summary.completion_percent == 5


def test_profile_reflects_collection_count_and_total_value_after_checkout(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    repository.checkout(
        "checkout-collection-001",
        (PurchaseLine("digital-01", "云端降噪耳机 Max", 4_999, 2),),
    )

    profile = repository.get_profile(date(2026, 7, 13))

    assert profile.collection_count == 2
    assert profile.total_asset_yuan == 9_998

