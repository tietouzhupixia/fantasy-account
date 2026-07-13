from datetime import date
from random import Random

from src.dream_support import DreamSupportKind, calculate_dream_support
from src.storage import SQLiteRepository


def test_subsidy_and_future_loan_cover_the_exact_cart_shortfall() -> None:
    for kind in (DreamSupportKind.SUBSIDY, DreamSupportKind.FUTURE_LOAN):
        support = calculate_dream_support(kind, 10_000, 28_554)

        assert support.grant_yuan == 18_554


def test_random_bonus_is_repeatable_and_never_less_than_8888() -> None:
    support = calculate_dream_support(
        DreamSupportKind.RANDOM_BONUS, 10_000, 28_554, rng=Random(7)
    )

    assert support.grant_yuan == 14_193


def test_billionaire_mode_can_pay_for_the_current_cart() -> None:
    support = calculate_dream_support(
        DreamSupportKind.BILLIONAIRE_MODE, 5_000, 1_200_000_000
    )

    assert 5_000 + support.grant_yuan >= 1_200_000_000
    assert 5_000 + support.grant_yuan >= 1_000_000_000


def test_virtual_balance_support_persists_without_creating_debt(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    before = repository.get_profile(date(2026, 7, 13)).balance_yuan

    repository.add_virtual_balance(18_554)

    assert repository.get_profile(date(2026, 7, 13)).balance_yuan == before + 18_554
