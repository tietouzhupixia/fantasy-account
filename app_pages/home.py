import streamlit as st

from src.catalog import list_products
from src.gamification import ACHIEVEMENTS, DAILY_TASKS
from src.runtime import get_repository, today_in_shanghai
from src.services import calculate_collection_completion, format_yuan
from src.ui import get_profile, render_virtual_notice


def render() -> None:
    profile = get_profile()
    completion = calculate_collection_completion(profile.collection_count, len(list_products()))

    st.title(f"{profile.nickname}的幻想账户")
    st.write("今天已经够辛苦了。先给自己发一笔钱，再买点不必真的付款的快乐。")
    render_virtual_notice()

    balance, assets, collection, progress = st.columns(4)
    balance.metric("虚拟余额", format_yuan(profile.balance_yuan))
    assets.metric("收藏总资产", format_yuan(profile.total_asset_yuan))
    collection.metric("已拥有", f"{profile.collection_count} 件")
    progress.metric("收藏完成度", f"{completion}%")

    st.subheader("今天想怎么放松？")
    col1, col2, col3 = st.columns(3)
    col1.page_link("app_pages/salary.py", label="领取今日工资", icon="💰")
    col2.page_link("app_pages/shop.py", label="去幻想商城", icon="🛍️")
    col3.page_link("app_pages/collection.py", label="查看收藏室", icon="🗝️")

    repository = get_repository()
    completed_tasks = set(repository.list_completed_daily_task_ids(today_in_shanghai()))
    unlocked_achievements = set(repository.list_unlocked_achievement_ids())
    st.subheader("今日小目标")
    for task in DAILY_TASKS:
        marker = "✅" if task.task_id in completed_tasks else "○"
        st.write(f"{marker} {task.title} · 完成奖励 {format_yuan(task.reward_yuan)}")

    st.subheader("我的成就")
    if not unlocked_achievements:
        st.caption("第一笔工资和第一件商品，都会成为你的第一枚勋章。")
    else:
        for achievement in ACHIEVEMENTS:
            if achievement.achievement_id in unlocked_achievements:
                st.write(f"🏆 {achievement.title} · 已获得 {format_yuan(achievement.reward_yuan)}")


render()
