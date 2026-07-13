from datetime import date

import pytest

from src.income import AlreadyClaimedError, IncomeClaim, IncomeItem
from src.storage import SQLiteRepository


def make_claim() -> IncomeClaim:
    return IncomeClaim(
        claim_date=date(2026, 7, 13),
        items=(
            IncomeItem("基本工资", 18_888),
            IncomeItem("精神损失补偿", 9_999),
        ),
    )


def test_recording_income_persists_claim_and_updates_balance(tmp_path) -> None:
    database_path = tmp_path / "fantasy.db"
    repository = SQLiteRepository(database_path)
    before = repository.get_profile(date(2026, 7, 13))

    repository.record_income_claim(make_claim())

    reopened = SQLiteRepository(database_path)
    after = reopened.get_profile(date(2026, 7, 13))
    stored_claim = reopened.get_income_claim(date(2026, 7, 13))
    assert after.balance_yuan == before.balance_yuan + 28_887
    assert after.today_income_yuan == 28_887
    assert stored_claim == make_claim()


def test_duplicate_date_rolls_back_without_adding_balance_twice(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    repository.record_income_claim(make_claim())
    balance_after_first_claim = repository.get_profile(date(2026, 7, 13)).balance_yuan

    with pytest.raises(AlreadyClaimedError, match="今日工资已经领取"):
        repository.record_income_claim(make_claim())

    assert repository.get_profile(date(2026, 7, 13)).balance_yuan == balance_after_first_claim


def test_profile_reports_zero_today_income_on_a_different_date(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    repository.record_income_claim(make_claim())

    profile = repository.get_profile(date(2026, 7, 14))

    assert profile.today_income_yuan == 0
    assert profile.balance_yuan == 128_732 + 28_887

