from datetime import date

from src.income import IncomeClaim, IncomeItem
from src.storage import PurchaseLine, SQLiteRepository


def test_first_income_achievement_awards_balance_only_once(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    repository.record_income_claim(
        IncomeClaim(date(2026, 7, 13), (IncomeItem("基本工资", 20_000),))
    )
    before = repository.get_profile(date(2026, 7, 13)).balance_yuan

    first_unlocks = repository.evaluate_achievements()
    after_first = repository.get_profile(date(2026, 7, 13)).balance_yuan
    second_unlocks = repository.evaluate_achievements()

    assert [unlock.achievement_id for unlock in first_unlocks] == ["first_income"]
    assert after_first == before + 1_888
    assert second_unlocks == ()


def test_first_purchase_and_mental_service_achievements_unlock_once(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    repository.checkout(
        "checkout-gamification-001",
        (PurchaseLine("relief-01", "领导的真诚道歉", 66_666, 1),),
    )

    unlocks = repository.evaluate_achievements()

    assert {unlock.achievement_id for unlock in unlocks} == {
        "first_purchase",
        "mental_service",
    }


def test_daily_task_reward_can_only_be_claimed_once_per_day(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    task_date = date(2026, 7, 13)
    before = repository.get_profile(task_date).balance_yuan

    first = repository.complete_daily_task(task_date, "view_collection")
    after_first = repository.get_profile(task_date).balance_yuan
    second = repository.complete_daily_task(task_date, "view_collection")

    assert first is not None
    assert after_first == before + first.reward_yuan
    assert second is None

