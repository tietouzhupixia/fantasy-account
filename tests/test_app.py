from streamlit.testing.v1 import AppTest


def test_app_entrypoint_loads_home_page_without_exception() -> None:
    app = AppTest.from_file("streamlit_app.py").run(timeout=10)

    assert not app.exception
    assert app.title[0].value.endswith("的幻想账户")

