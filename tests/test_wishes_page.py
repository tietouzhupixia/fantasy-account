from streamlit.testing.v1 import AppTest


def open_wishes_page() -> AppTest:
    app = AppTest.from_file("streamlit_app.py").run(timeout=10)
    return app.switch_page("app_pages/wishes.py").run(timeout=10)


def test_wishes_page_creates_a_virtual_substitute(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FANTASY_DB_PATH", str(tmp_path / "fantasy.db"))
    app = open_wishes_page()

    app.text_input(key="wish_name").input("新电脑")
    app.number_input(key="wish_price").set_value(12_999)
    app.text_area(key="wish_reason").input("最近工作太累")
    app.button(key="create_wish").click().run(timeout=10)

    assert any("已虚拟拥有" in message.value for message in app.success)
    assert "银河新电脑 X1" in [heading.value for heading in app.subheader]

