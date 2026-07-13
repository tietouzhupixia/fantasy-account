from streamlit.testing.v1 import AppTest

from src.storage import PurchaseLine, SQLiteRepository


def open_collection_page() -> AppTest:
    app = AppTest.from_file("streamlit_app.py").run(timeout=10)
    return app.switch_page("app_pages/collection.py").run(timeout=10)


def test_collection_page_shows_empty_state_then_purchased_room(tmp_path, monkeypatch) -> None:
    database_path = tmp_path / "fantasy.db"
    monkeypatch.setenv("FANTASY_DB_PATH", str(database_path))

    empty_app = open_collection_page()
    assert any("空" in message.value for message in empty_app.info)

    repository = SQLiteRepository(database_path)
    repository.checkout(
        "checkout-collection-page-001",
        (PurchaseLine("digital-01", "云端降噪耳机 Max", 4_999, 1),),
    )

    collection_app = open_collection_page()
    assert "我的数码仓库" in [heading.value for heading in collection_app.subheader]
    assert "云端降噪耳机 Max" in [heading.value for heading in collection_app.subheader]

