from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest

from src.catalog import list_products
from src.ui import shared_styles


def test_shared_styles_include_visible_keyboard_focus_and_mobile_rule() -> None:
    styles = shared_styles()

    assert ":focus-visible" in styles
    assert "@media (max-width: 640px)" in styles


def test_product_images_are_local_optimized_webp_assets() -> None:
    products = list_products()

    assert len(products) >= 36
    for product in products:
        image_path = Path(product.image_path)
        assert image_path.is_file()
        assert image_path.suffix == ".webp"
        assert image_path.stat().st_size <= 120_000
        with Image.open(image_path) as image:
            assert image.size == (512, 512)


def test_every_registered_page_has_a_smoke_render() -> None:
    for page_path in (
        "app_pages/home.py",
        "app_pages/salary.py",
        "app_pages/shop.py",
        "app_pages/collection.py",
        "app_pages/wishes.py",
    ):
        app = AppTest.from_file("streamlit_app.py").run(timeout=10)
        app.switch_page(page_path).run(timeout=10)

        assert not app.exception, page_path
