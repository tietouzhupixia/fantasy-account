import streamlit as st

from src.models import Profile
from src.runtime import get_repository, today_in_shanghai


def shared_styles() -> str:
    """Return the small, shared accessibility layer used by every page."""
    return """
    <style>
    :root {
        --fantasy-focus-ring: #8A3D00;
        --fantasy-surface: #FFFDF8;
    }

    .stApp button:focus-visible,
    .stApp a:focus-visible,
    .stApp input:focus-visible,
    .stApp textarea:focus-visible,
    .stApp [role="combobox"]:focus-visible {
        outline: 3px solid var(--fantasy-focus-ring) !important;
        outline-offset: 3px;
    }

    [data-testid="stMetric"] {
        border-left: 3px solid #B45309;
        padding-left: 0.75rem;
    }

    @media (max-width: 640px) {
        .stApp [data-testid="stHorizontalBlock"] {
            gap: 0.75rem;
        }
    }
    </style>
    """


def apply_shared_styles() -> None:
    st.markdown(shared_styles(), unsafe_allow_html=True)


def get_profile() -> Profile:
    return get_repository().get_profile(today_in_shanghai())


def render_virtual_notice() -> None:
    st.caption("本应用中的收入、余额、银行与商品均为虚构内容，仅供娱乐解压，不涉及真钱。")
