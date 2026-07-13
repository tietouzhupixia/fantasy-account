from datetime import date
from random import Random

import pytest

from src.income import AlreadyClaimedError, claim_daily_income, generate_income_claim


def test_daily_income_is_reproducible_with_an_injected_random_source() -> None:
    claim_date = date(2026, 7, 13)

    first = generate_income_claim(claim_date, Random(996))
    second = generate_income_claim(claim_date, Random(996))

    assert first == second


def test_daily_income_contains_salary_and_two_to_four_random_rewards() -> None:
    claim = generate_income_claim(date(2026, 7, 13), Random(42))

    assert claim.items[0].name == "基本工资"
    assert 3 <= len(claim.items) <= 5
    assert len({item.name for item in claim.items}) == len(claim.items)


def test_daily_income_amounts_are_positive_integer_yuan_and_total_matches() -> None:
    claim = generate_income_claim(date(2026, 7, 13), Random(7))

    assert all(isinstance(item.amount_yuan, int) for item in claim.items)
    assert all(item.amount_yuan > 0 for item in claim.items)
    assert claim.total_yuan == sum(item.amount_yuan for item in claim.items)


def test_claiming_twice_on_the_same_date_is_rejected() -> None:
    today = date(2026, 7, 13)

    with pytest.raises(AlreadyClaimedError, match="今日工资已经领取"):
        claim_daily_income(today, last_claim_date=today, rng=Random(1))


def test_claiming_on_the_next_date_is_allowed() -> None:
    claim = claim_daily_income(
        date(2026, 7, 14),
        last_claim_date=date(2026, 7, 13),
        rng=Random(1),
    )

    assert claim.claim_date == date(2026, 7, 14)

