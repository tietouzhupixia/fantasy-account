from collections.abc import Mapping

from src.models import Product


def add_product_to_cart(cart: Mapping[str, int], product_id: str) -> dict[str, int]:
    updated_cart = dict(cart)
    updated_cart[product_id] = updated_cart.get(product_id, 0) + 1
    return updated_cart


def remove_product_from_cart(cart: Mapping[str, int], product_id: str) -> dict[str, int]:
    updated_cart = dict(cart)
    quantity = updated_cart.get(product_id, 0)
    if quantity <= 1:
        updated_cart.pop(product_id, None)
    else:
        updated_cart[product_id] = quantity - 1
    return updated_cart


def cart_total_yuan(
    cart: Mapping[str, int], product_index: Mapping[str, Product]
) -> int:
    return sum(
        product_index[product_id].price_yuan * quantity
        for product_id, quantity in cart.items()
    )
