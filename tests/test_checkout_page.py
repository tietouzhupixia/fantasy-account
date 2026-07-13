from streamlit.testing.v1 import AppTest


def open_shop_page() -> AppTest:
    app = AppTest.from_file("streamlit_app.py").run(timeout=10)
    return app.switch_page("app_pages/shop.py").run(timeout=10)


def test_shop_page_adds_to_cart_and_checks_out(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FANTASY_DB_PATH", str(tmp_path / "fantasy.db"))
    app = open_shop_page()

    app.button(key="add_digital-01").click().run(timeout=10)
    assert app.button(key="checkout_cart").disabled is False

    app.button(key="checkout_cart").click().run(timeout=10)
    assert any("购买成功" in message.value for message in app.success)
    assert app.button(key="checkout_cart").disabled is True


def test_shop_page_can_remove_a_selected_cart_item(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FANTASY_DB_PATH", str(tmp_path / "fantasy.db"))
    app = open_shop_page()

    app.button(key="add_digital-01").click().run(timeout=10)
    app.button(key="remove_digital-01").click().run(timeout=10)

    assert app.button(key="checkout_cart").disabled is True


def test_shop_page_turns_insufficient_balance_into_dream_support(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FANTASY_DB_PATH", str(tmp_path / "fantasy.db"))
    app = open_shop_page()

    app.button(key="add_home-05").click().run(timeout=10)
    app.button(key="checkout_cart").click().run(timeout=10)

    assert any("特别补贴" in message.value for message in app.info)
    app.button(key="support_subsidy").click().run(timeout=10)

    assert any("梦想补贴到账" in message.value for message in app.success)
