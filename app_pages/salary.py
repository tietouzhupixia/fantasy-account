from random import Random

import streamlit as st

from src.income import AlreadyClaimedError, IncomeClaim, generate_income_claim
from src.runtime import get_repository, today_in_shanghai
from src.services import format_yuan
from src.ui import render_virtual_notice


def render_claim(claim: IncomeClaim, balance_yuan: int) -> None:
    st.subheader("今日收入明细")
    st.table(
        [
            {"收入项目": item.name, "金额": format_yuan(item.amount_yuan)}
            for item in claim.items
        ]
    )
    st.metric("今日总收入", format_yuan(claim.total_yuan))
    st.info(
        "【幻想银行·娱乐通知】您尾号 996 的幻想账户收到虚拟工资"
        f"{format_yuan(claim.total_yuan)}，当前虚拟余额"
        f"{format_yuan(balance_yuan)}。"
    )


def render() -> None:
    st.title("今日到账")
    st.write("把认真生活的每一分钟，都折算成一笔理直气壮的虚拟收入。")
    render_virtual_notice()
    repository = get_repository()
    today = today_in_shanghai()
    claim = repository.get_income_claim(today)
    just_claimed_total = st.session_state.pop("salary_just_claimed_total", None)

    if claim is None:
        if st.button("领取今日工资", key="claim_salary", type="primary"):
            claim = generate_income_claim(today, Random())
            try:
                repository.record_income_claim(claim)
                st.session_state.salary_just_claimed_total = claim.total_yuan
                rewards = [
                    *repository.evaluate_achievements(),
                    repository.complete_daily_task(today, "claim_income"),
                ]
                st.session_state.salary_just_reward_names = [
                    reward.title for reward in rewards if reward is not None
                ]
            except AlreadyClaimedError:
                pass
            st.rerun()
        return

    if just_claimed_total is not None:
        st.success(f"您的幻想账户已到账 {format_yuan(just_claimed_total)}")
        reward_names = st.session_state.pop("salary_just_reward_names", [])
        if reward_names:
            st.success(f"额外解锁：{'、'.join(reward_names)}")
        st.balloons()
    st.warning("今日已领取。好好花掉这笔虚拟工资，明天再来。")
    st.button(
        "今日工资已领取",
        key="claim_salary",
        type="primary",
        disabled=True,
    )
    render_claim(claim, repository.get_profile(today).balance_yuan)


render()
