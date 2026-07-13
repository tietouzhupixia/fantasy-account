from streamlit.testing.v1 import AppTest


def open_salary_page() -> AppTest:
    app = AppTest.from_file("streamlit_app.py").run(timeout=10)
    return app.switch_page("app_pages/salary.py").run(timeout=10)


def test_salary_page_claims_income_and_persists_daily_lock(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FANTASY_DB_PATH", str(tmp_path / "fantasy.db"))
    app = open_salary_page()

    assert not app.exception
    assert app.button(key="claim_salary").disabled is False

    app.button(key="claim_salary").click().run(timeout=10)

    assert not app.exception
    assert any("到账" in message.value for message in app.success)
    assert any("幻想银行·娱乐通知" in message.value for message in app.info)
    assert app.button(key="claim_salary").disabled is True

    restarted_app = open_salary_page()
    assert restarted_app.button(key="claim_salary").disabled is True
    assert any("今日已领取" in message.value for message in restarted_app.warning)

