"""Shared visual system and single navigation menu for Q-Cryptonix."""
from __future__ import annotations

import streamlit as st

# Keep the same Page objects for navigation registration and every page link.
PAGES = {
    "home": st.Page("pages/0_Home.py", title="Home", icon="🏠", default=True),
    "simulator": st.Page("pages/1_BB84_Simulator.py", title="BB84 Simulator", icon="🔐"),
    "visual": st.Page("pages/2_Visual_Entropy_Lab.py", title="Visual Entropy Lab", icon="🎞️"),
    "eve": st.Page("pages/3_Eve_Attack_Lab.py", title="Eve Attack Lab", icon="🛡️"),
    "research": st.Page("pages/4_Statistical_Research.py", title="Statistical Research", icon="📊"),
    "methodology": st.Page("pages/5_Protocol_Methodology.py", title="Protocol & Methodology", icon="📘"),
}
PATH_TO_KEY = {
    "pages/0_Home.py": "home",
    "pages/1_BB84_Simulator.py": "simulator",
    "pages/2_Visual_Entropy_Lab.py": "visual",
    "pages/3_Eve_Attack_Lab.py": "eve",
    "pages/4_Statistical_Research.py": "research",
    "pages/5_Protocol_Methodology.py": "methodology",
}


def registered_pages():
    return list(PAGES.values())


def _page_for(key: str):
    return PAGES[key]


def apply_branding(active: str) -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
        .stApp { background: radial-gradient(ellipse at 85% 0%, #172b43 0%, #0a1220 42%, #080e18 100%); }
        [data-testid="stSidebar"] { background: #0d1928; border-right: 1px solid #20354b; }
        [data-testid="stSidebar"] .stMarkdown p { color: #a9bbcf; }
        h1, h2, h3 { letter-spacing: -0.035em; }
        h1 { font-weight: 800 !important; }
        [data-testid="stMetric"] { background: linear-gradient(145deg, #14263a, #101d2d); border: 1px solid #28415a; padding: 18px 20px; border-radius: 16px; }
        [data-testid="stMetricLabel"] { color: #9db1c8 !important; }
        [data-testid="stMetricValue"] { color: #f2f7ff !important; }
        div.stButton > button, div.stDownloadButton > button, a[data-testid="stPageLink-NavLink"] {
          border-radius: 11px; border: 1px solid #31516b; font-weight: 700;
        }
        div.stButton > button[kind="primary"] { background: linear-gradient(100deg,#20a997,#3bcdbb); border: 0; color: #07151c; }
        .qc-eyebrow { color:#42d6c5; font: 500 0.78rem 'DM Mono', monospace; letter-spacing:.16em; text-transform:uppercase; }
        .qc-hero { padding: 34px; border:1px solid #29445c; border-radius:22px; background:linear-gradient(120deg,rgba(27,55,78,.95),rgba(14,27,43,.88)); margin: 8px 0 22px; }
        .qc-hero h1 { font-size: clamp(2.3rem,5vw,4rem); margin:.25rem 0; }
        .qc-hero p { color:#b5c6d8; max-width:760px; font-size:1.05rem; }
        .qc-card { height:100%; padding:22px; border-radius:17px; border:1px solid #29445c; background:linear-gradient(145deg,#14263a,#0e1a29); }
        .qc-card .num { color:#42d6c5; font:500 .78rem 'DM Mono',monospace; }
        .qc-card h3 { margin:.45rem 0; font-size:1.15rem; }
        .qc-card p { color:#a9bbcf; font-size:.92rem; min-height:58px; }
        .qc-tag { display:inline-block; padding:4px 9px; border:1px solid #31516b; border-radius:99px; color:#8fe9dc; font: .72rem 'DM Mono',monospace; }
        .stCaption, [data-testid="stCaptionContainer"] { color:#8fa4ba; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.sidebar:
        st.markdown("## 🔐 Q-CRYPTONIX")
        st.caption("QUANTUM SECURITY RESEARCH LAB")
        st.divider()
        for key in ("home", "simulator", "visual", "eve", "research", "methodology"):
            page = PAGES[key]
            st.page_link(page, label=page.title, icon=page.icon, use_container_width=True)
        st.divider()
        st.caption(f"CURRENT WORKSPACE · {active}")
        st.caption("BB84 • Qiskit Aer • Statistical analysis")
        st.caption("Educational simulator — not production QKD.")


def page_header(eyebrow: str, title: str, description: str) -> None:
    st.page_link(PAGES["home"], label="← Back to research overview", icon="🏠")
    st.markdown(f'<div class="qc-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(description)


def nav_card(number: str, title: str, description: str, tag: str, page: str) -> None:
    st.markdown(
        f'<div class="qc-card"><div class="num">{number} / Q-CRYPTONIX</div>'
        f'<h3>{title}</h3><p>{description}</p><span class="qc-tag">{tag}</span></div>',
        unsafe_allow_html=True,
    )
    key = PATH_TO_KEY[page]
    st.page_link(PAGES[key], label=f"Open {title}  →", use_container_width=True)
