import streamlit as st

from src.ui import apply_shared_styles


st.set_page_config(
    page_title="下班后幻想账户",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_shared_styles()

pages = {
    "幻想账户": [
        st.Page("app_pages/home.py", title="资产首页", icon="🏠", url_path="home", default=True),
        st.Page("app_pages/salary.py", title="今日到账", icon="💰", url_path="salary"),
    ],
    "消费与收藏": [
        st.Page("app_pages/shop.py", title="幻想商城", icon="🛍️", url_path="shop"),
        st.Page("app_pages/collection.py", title="我的收藏室", icon="🗝️", url_path="collection"),
        st.Page("app_pages/wishes.py", title="现实愿望替身", icon="🌙", url_path="wishes"),
    ],
}

navigation = st.navigation(pages)
navigation.run()
