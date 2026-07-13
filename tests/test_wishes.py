from datetime import date

import pytest

from src.storage import SQLiteRepository
from src.wishes import WishStatus, create_virtual_name


def test_virtual_name_turns_a_real_wish_into_a_fantasy_version() -> None:
    assert create_virtual_name("新电脑") == "银河新电脑 X1"


def test_wish_substitute_persists_without_changing_virtual_balance(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    balance_before = repository.get_profile(date(2026, 7, 13)).balance_yuan

    wish = repository.add_wish_substitute("新电脑", 12_999, "最近工作太累")

    assert wish.virtual_name == "银河新电脑 X1"
    assert wish.status == WishStatus.VIRTUALLY_OWNED
    assert repository.list_wish_substitutes() == (wish,)
    assert repository.get_profile(date(2026, 7, 13)).balance_yuan == balance_before


def test_wish_substitute_status_can_be_updated_to_a_reflection_outcome(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    wish = repository.add_wish_substitute("新电脑", 12_999, "最近工作太累")

    updated = repository.update_wish_status(wish.wish_id, WishStatus.DESIRE_FADED)

    assert updated.status == WishStatus.DESIRE_FADED


def test_wish_rejects_blank_name_or_non_positive_price(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")

    with pytest.raises(ValueError, match="名称"):
        repository.add_wish_substitute("  ", 12_999, "最近工作太累")
    with pytest.raises(ValueError, match="价格"):
        repository.add_wish_substitute("新电脑", 0, "最近工作太累")

