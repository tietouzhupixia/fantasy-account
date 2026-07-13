from streamlit.testing.v1 import AppTest


def open_shop_page() -> AppTest:
    app = AppTest.from_file("streamlit_app.py").run(timeout=10)
    return app.switch_page("app_pages/shop.py").run(timeout=10)


def test_shop_page_renders_product_images_and_filters_by_category_and_keyword() -> None:
    app = open_shop_page()

    assert not app.exception
    assert app.selectbox(key="shop_category").value == "全部"

    app.selectbox(key="shop_category").select("心动收藏").run(timeout=10)
    assert len(app.subheader) == 6

    app.text_input(key="shop_search").input("抱抱").run(timeout=10)
    rendered_headings = [heading.value for heading in app.subheader]
    assert rendered_headings == ["喜欢的人的抱抱"]
