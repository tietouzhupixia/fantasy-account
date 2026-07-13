from pathlib import Path

from src.catalog import list_products


def test_seed_catalog_contains_at_least_thirty_original_products() -> None:
    products = list_products()

    assert len(products) >= 30
    assert len({product.product_id for product in products}) == len(products)
    assert all(product.price_yuan > 0 for product in products)


def test_seed_catalog_covers_mvp_categories_and_workplace_relief() -> None:
    products = list_products()
    categories = {product.category for product in products}
    workplace_names = [
        product.name
        for product in products
        if product.category in {"精神服务", "离谱商品"}
    ]

    assert {"数码", "汽车", "房产", "精神服务", "离谱商品"} <= categories
    assert any("领导" in name and "道歉" in name for name in workplace_names)
    assert len(workplace_names) >= 8


def test_product_prices_are_integer_yuan_amounts() -> None:
    assert all(isinstance(product.price_yuan, int) for product in list_products())


def test_romantic_collection_is_expensive_and_contains_affection_items() -> None:
    romantic_products = [
        product for product in list_products() if product.category == "心动收藏"
    ]
    names = {product.name for product in romantic_products}

    assert len(romantic_products) >= 6
    assert "喜欢的人的抱抱" in names
    assert "喜欢的人的亲亲" in names
    assert min(product.price_yuan for product in romantic_products) >= 8_888_888


def test_every_product_has_a_local_image_and_accessible_alt_text() -> None:
    for product in list_products():
        image_path = Path(product.image_path)
        assert image_path.is_file(), f"missing image for {product.product_id}"
        assert image_path.suffix.lower() in {".png", ".webp"}
        assert product.image_alt.strip()
        assert product.name in product.image_alt
