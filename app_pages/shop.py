from uuid import uuid4

import streamlit as st

from src.cart import add_product_to_cart, cart_total_yuan, remove_product_from_cart
from src.catalog import list_products
from src.dream_support import DreamSupportKind, calculate_dream_support
from src.storage import InsufficientBalanceError, PurchaseLine
from src.runtime import get_repository, today_in_shanghai
from src.services import format_yuan
from src.ui import get_profile, render_virtual_notice


def render() -> None:
    st.title("幻想商城")
    st.write("不用比较参数，不用看花呗，只挑今天最想拥有的快乐。")
    render_virtual_notice()

    products = list_products()
    product_index = {product.product_id: product for product in products}
    if "cart" not in st.session_state:
        st.session_state.cart = {}
    cart = {
        product_id: quantity
        for product_id, quantity in st.session_state.cart.items()
        if product_id in product_index and quantity > 0
    }
    st.session_state.cart = cart
    cart_total = cart_total_yuan(cart, product_index)
    profile = get_profile()
    categories = ["全部", *dict.fromkeys(product.category for product in products)]
    filter_column, search_column, balance_column, cart_column = st.columns((1, 2, 1, 1))
    selected = filter_column.selectbox("商品类别", categories, key="shop_category")
    keyword = search_column.text_input(
        "搜索商品",
        key="shop_search",
        placeholder="例如：抱抱、周一、电脑",
    ).strip()
    balance_column.metric("虚拟余额", format_yuan(profile.balance_yuan))
    cart_column.metric("购物车", f"{sum(cart.values())} 件", format_yuan(cart_total))

    just_completed_total = st.session_state.pop("checkout_just_completed_total", None)
    dream_support_feedback = st.session_state.pop("dream_support_feedback", None)
    with st.expander("我的购物车", expanded=bool(cart)):
        if just_completed_total is not None:
            st.success(f"购买成功，已花掉 {format_yuan(just_completed_total)} 虚拟余额。")
            reward_names = st.session_state.pop("checkout_just_reward_names", [])
            if reward_names:
                st.success(f"额外解锁：{'、'.join(reward_names)}")
        if dream_support_feedback is not None:
            st.success(dream_support_feedback)
        if not cart:
            st.info("购物车还是空的。挑一件最想拥有的快乐吧。")
            st.button("结算购物车", key="checkout_cart", disabled=True)
        else:
            for product_id, quantity in cart.items():
                product = product_index[product_id]
                name_column, quantity_column, subtotal_column, remove_column = st.columns(
                    (3, 1, 1, 1)
                )
                name_column.write(product.name)
                quantity_column.write(f"× {quantity}")
                subtotal_column.write(format_yuan(product.price_yuan * quantity))
                if remove_column.button("移除一件", key=f"remove_{product_id}"):
                    st.session_state.cart = remove_product_from_cart(cart, product_id)
                    st.rerun()
            st.markdown(f"**合计：{format_yuan(cart_total)}**")
            if profile.balance_yuan < cart_total:
                st.info(
                    "当前余额不足，但幻想银行决定为你的梦想提供特别补贴。"
                )
                support_columns = st.columns(4)
                support_buttons = (
                    ("立即领取梦想补贴", DreamSupportKind.SUBSIDY),
                    ("触发随机奖金", DreamSupportKind.RANDOM_BONUS),
                    ("向未来的自己借钱", DreamSupportKind.FUTURE_LOAN),
                    ("切换世界首富模式", DreamSupportKind.BILLIONAIRE_MODE),
                )
                for column, (label, kind) in zip(support_columns, support_buttons):
                    if column.button(label, key=f"support_{kind.value}"):
                        support = calculate_dream_support(
                            kind, profile.balance_yuan, cart_total
                        )
                        get_repository().add_virtual_balance(support.grant_yuan)
                        st.session_state.dream_support_feedback = (
                            f"{support.title}：{format_yuan(support.grant_yuan)}。"
                            f"{support.message}"
                        )
                        st.rerun()
            if st.button("结算购物车", key="checkout_cart", type="primary"):
                lines = tuple(
                    PurchaseLine(
                        product_id=product_id,
                        product_name=product_index[product_id].name,
                        unit_price_yuan=product_index[product_id].price_yuan,
                        quantity=quantity,
                    )
                    for product_id, quantity in cart.items()
                )
                try:
                    receipt = get_repository().checkout(str(uuid4()), lines)
                except InsufficientBalanceError:
                    st.info("梦想支持已准备好，请任选一种方式继续。")
                else:
                    rewards = list(get_repository().evaluate_achievements())
                    if any(product_id.startswith("relief-") for product_id in cart):
                        daily_reward = get_repository().complete_daily_task(
                            today_in_shanghai(), "buy_mental_service"
                        )
                        if daily_reward is not None:
                            rewards.append(daily_reward)
                    st.session_state.cart = {}
                    st.session_state.checkout_just_completed_total = receipt.total_yuan
                    st.session_state.checkout_just_reward_names = [
                        reward.title for reward in rewards
                    ]
                    st.rerun()

    visible = tuple(
        product
        for product in products
        if (selected == "全部" or product.category == selected)
        and (not keyword or keyword.casefold() in (product.name + product.description).casefold())
    )

    if not visible:
        st.info("没有找到这件幻想商品。换个关键词，或者去看看离谱商品专区。")
        return

    for start_index in range(0, len(visible), 3):
        for column, product in zip(st.columns(3), visible[start_index : start_index + 3]):
            with column:
                with st.container(border=True):
                    st.image(
                        product.image_path,
                        caption=product.image_alt,
                        width="stretch",
                    )
                    st.subheader(product.name)
                    st.caption(f"{product.category} · {product.rarity}")
                    st.write(product.description)
                    st.markdown(f"**{format_yuan(product.price_yuan)}**")
                    if st.button("加入购物车", key=f"add_{product.product_id}"):
                        st.session_state.cart = add_product_to_cart(
                            st.session_state.cart, product.product_id
                        )
                        st.rerun()


render()
