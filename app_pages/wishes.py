import streamlit as st

from src.runtime import get_repository
from src.services import format_yuan
from src.ui import render_virtual_notice
from src.wishes import WishStatus


def render() -> None:
    st.title("现实愿望替身")
    st.write("先在虚拟世界拥有它，再看看真实的欲望会不会慢慢散去。")
    render_virtual_notice()
    st.info("现实价格只用于记录愿望，不会扣减虚拟余额，也不会发生真实购买。")

    repository = get_repository()
    just_created_name = st.session_state.pop("wish_just_created_name", None)
    if just_created_name is not None:
        st.success(f"{just_created_name} 已虚拟拥有。先享受拥有感，再慢慢判断现实里是否真的需要。")

    st.subheader("给一个现实愿望做替身")
    name = st.text_input("想要的东西", key="wish_name", placeholder="例如：新电脑")
    price = st.number_input("现实价格", key="wish_price", min_value=1, value=12_999)
    reason = st.text_area(
        "为什么想要它", key="wish_reason", placeholder="例如：最近工作太累"
    )
    if st.button("生成虚拟替身", key="create_wish", type="primary"):
        try:
            wish = repository.add_wish_substitute(name, int(price), reason)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state.wish_just_created_name = wish.virtual_name
            st.rerun()

    wishes = repository.list_wish_substitutes()
    if not wishes:
        st.caption("还没有愿望替身。可以从一件现实里舍不得买的东西开始。")
        return

    st.subheader("我的愿望替身")
    status_options = list(WishStatus)
    for wish in wishes:
        with st.container(border=True):
            st.subheader(wish.virtual_name)
            st.caption(f"现实愿望：{wish.real_name} · 参考价：{format_yuan(wish.real_price_yuan)}")
            if wish.reason:
                st.write(f"想要原因：{wish.reason}")
            current_index = status_options.index(wish.status)
            selected_status = st.selectbox(
                "现在的想法",
                status_options,
                index=current_index,
                format_func=lambda status: status.value,
                key=f"wish_status_{wish.wish_id}",
            )
            if st.button("保存想法", key=f"save_wish_{wish.wish_id}"):
                repository.update_wish_status(wish.wish_id, selected_status)
                st.rerun()


render()
