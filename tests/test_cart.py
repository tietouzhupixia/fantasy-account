from datetime import date
import pytest

from src.cart import add_product_to_cart, cart_total_yuan, remove_product_from_cart
from src.catalog import list_products
from src.income import IncomeClaim, IncomeItem
from src.storage import InsufficientBalanceError, PurchaseLine, SQLiteRepository


def test_adding_the_same_product_twice_merges_its_quantity() -> None:
    cart = add_product_to_cart({}, "digital-01")
    cart = add_product_to_cart(cart, "digital-01")

    assert cart == {"digital-01": 2}


def test_removing_one_selected_product_decrements_then_removes_the_line() -> None:
    cart = {"digital-01": 2, "digital-04": 1}

    after_one_removal = remove_product_from_cart(cart, "digital-01")
    after_last_removal = remove_product_from_cart(after_one_removal, "digital-04")

    assert after_one_removal == {"digital-01": 1, "digital-04": 1}
    assert after_last_removal == {"digital-01": 1}


def test_cart_total_uses_catalog_prices() -> None:
    product_index = {product.product_id: product for product in list_products()}

    total = cart_total_yuan({"digital-01": 2, "digital-04": 1}, product_index)

    assert total == 13_886


def test_checkout_updates_balance_and_persists_purchase_lines(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    repository.record_income_claim(
        IncomeClaim(date(2026, 7, 13), (IncomeItem("基本工资", 50_000),))
    )
    before = repository.get_profile(date(2026, 7, 13)).balance_yuan
    lines = (
        PurchaseLine("digital-01", "云端降噪耳机 Max", 4_999, 2),
        PurchaseLine("digital-04", "极光掌机", 3_888, 1),
    )

    receipt = repository.checkout("checkout-001", lines)

    assert receipt.total_yuan == 13_886
    assert receipt.checkout_id == "checkout-001"
    assert repository.get_profile(date(2026, 7, 13)).balance_yuan == before - 13_886
    assert repository.list_purchases() == lines


def test_insufficient_balance_creates_no_purchase_or_balance_change(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    before = repository.get_profile(date(2026, 7, 13)).balance_yuan

    with pytest.raises(InsufficientBalanceError, match="虚拟余额不足"):
        repository.checkout(
            "checkout-002",
            (PurchaseLine("moon-base", "月球无会议基地", 888_888_888, 1),),
        )

    assert repository.get_profile(date(2026, 7, 13)).balance_yuan == before
    assert repository.list_purchases() == ()


def test_repeating_a_checkout_id_is_idempotent(tmp_path) -> None:
    repository = SQLiteRepository(tmp_path / "fantasy.db")
    line = PurchaseLine("digital-01", "云端降噪耳机 Max", 4_999, 1)

    first_receipt = repository.checkout("checkout-003", (line,))
    balance_after_first = repository.get_profile(date(2026, 7, 13)).balance_yuan
    second_receipt = repository.checkout("checkout-003", (line,))

    assert second_receipt == first_receipt
    assert repository.get_profile(date(2026, 7, 13)).balance_yuan == balance_after_first
    assert repository.list_purchases() == (line,)
