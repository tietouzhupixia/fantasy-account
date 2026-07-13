import streamlit as st

from src.catalog import list_products
from src.collection import build_collection, collection_summary, group_collection_by_room
from src.runtime import get_repository, today_in_shanghai
from src.services import format_yuan
from src.ui import render_virtual_notice


def render() -> None:
    st.title("我的收藏室")
    st.write("这里不展示消费账单，只展示你替自己争取过的快乐。")
    render_virtual_notice()

    products = list_products()
    product_index = {product.product_id: product for product in products}
    repository = get_repository()
    daily_reward = repository.complete_daily_task(today_in_shanghai(), "view_collection")
    if daily_reward is not None:
        st.success(f"每日任务完成：{daily_reward.title}，获得 {format_yuan(daily_reward.reward_yuan)}")
    collection = build_collection(repository.list_purchases(), product_index)
    summary = collection_summary(collection, catalog_size=len(products))

    item_count, total_value, completion = st.columns(3)
    item_count.metric("收藏件数", f"{summary.item_count} 件")
    total_value.metric("收藏总价值", format_yuan(summary.total_value_yuan))
    completion.metric("收藏完成度", f"{summary.completion_percent}%")

    if not collection:
        st.info("收藏室还是空的。去幻想商城买下第一件不必真的付款的快乐吧。")
        return

    for room_name, room_items in group_collection_by_room(collection).items():
        st.subheader(room_name)
        for start_index in range(0, len(room_items), 3):
            for column, item in zip(st.columns(3), room_items[start_index : start_index + 3]):
                with column:
                    with st.container(border=True):
                        st.image(
                            item.product.image_path,
                            caption=item.product.image_alt,
                            width="stretch",
                        )
                        st.subheader(item.product.name)
                        st.caption(f"{item.product.category} · {item.product.rarity}")
                        st.write(f"拥有数量：{item.quantity}")
                        st.write(f"买入单价：{format_yuan(item.unit_price_yuan)}")
                        st.markdown(f"**收藏价值：{format_yuan(item.total_value_yuan)}**")


render()
