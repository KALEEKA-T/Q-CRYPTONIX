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
    "distillation": st.Page("pages/6_Key_Distillation_Lab.py", title="Key Distillation Lab", icon="🧮"),
    "channel": st.Page("pages/7_Channel_Characterization.py", title="Channel Characterization", icon="🧭"),
    "state": st.Page("pages/8_Quantum_State_Explorer.py", title="Quantum State Explorer", icon="⚛️"),
    "bell": st.Page("pages/9_Bell_Correlation_Lab.py", title="Bell Correlation Lab", icon="🔔"),
    "reconciliation": st.Page("pages/10_Error_Reconciliation_Lab.py", title="Error Reconciliation Lab", icon="🧩"),
    "network": st.Page("pages/11_QKD_Network_Planner.py", title="QKD Network Planner", icon="🕸️"),
    "diagnostics": st.Page("pages/12_Randomness_Diagnostics.py", title="Randomness Diagnostics", icon="🧪"),
    "reports": st.Page("pages/13_Experiment_Report_Studio.py", title="Experiment Report Studio", icon="📑"),
}
PATH_TO_KEY = {
    "pages/0_Home.py": "home",
    "pages/1_BB84_Simulator.py": "simulator",
    "pages/2_Visual_Entropy_Lab.py": "visual",
    "pages/3_Eve_Attack_Lab.py": "eve",
    "pages/4_Statistical_Research.py": "research",
    "pages/5_Protocol_Methodology.py": "methodology",
    "pages/6_Key_Distillation_Lab.py": "distillation",
    "pages/7_Channel_Characterization.py": "channel",
    "pages/8_Quantum_State_Explorer.py": "state",
    "pages/9_Bell_Correlation_Lab.py": "bell",
    "pages/10_Error_Reconciliation_Lab.py": "reconciliation",
    "pages/11_QKD_Network_Planner.py": "network",
    "pages/12_Randomness_Diagnostics.py": "diagnostics",
    "pages/13_Experiment_Report_Studio.py": "reports",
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
        .stApp { background: radial-gradient(ellipse at 12% 0%, #24104a 0%, #0b091b 42%, #070711 100%); color: #f7f4ff; }
        [data-testid="stHeader"] { background: rgba(9,8,22,.92); }
        [data-testid="stSidebar"] { background: linear-gradient(180deg,#17132d,#0e1023); border-right: 1px solid #42306c; }
        [data-testid="stSidebar"] .stMarkdown p,
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #bdb2df; }
        h1, h2, h3 { color: #ffffff; letter-spacing: -0.035em; }
        h1 { font-weight: 800 !important; }
        [data-testid="stMetric"] { background: linear-gradient(145deg,#21183c,#12172b); border: 1px solid #59418a; padding: 18px 20px; border-radius: 16px; box-shadow: 0 0 22px rgba(167,90,255,.10); }
        [data-testid="stMetricLabel"] { color: #c5b9e8 !important; }
        [data-testid="stMetricValue"] { color: #f7f4ff !important; }
        div.stButton > button, div.stDownloadButton > button, a[data-testid="stPageLink-NavLink"] {
          border-radius: 11px; border: 1px solid #7454b8; color: #f7f4ff; font-weight: 700; background: #21183c;
        }
        div.stButton > button:hover, div.stDownloadButton > button:hover, a[data-testid="stPageLink-NavLink"]:hover {
          border-color: #c7ff3d; color: #c7ff3d; background: #2a2048; box-shadow: 0 0 16px rgba(199,255,61,.18);
        }
        div.stButton > button[kind="primary"] { background: linear-gradient(100deg,#a855f7,#ec4899); border: 1px solid #e879f9; color: #ffffff; }
        div.stButton > button[kind="primary"]:hover { background: linear-gradient(100deg,#9333ea,#db2777); border-color: #c7ff3d; color: #ffffff; }
        .qc-eyebrow { color:#c7ff3d; font: 500 0.78rem 'DM Mono',monospace; letter-spacing:.16em; text-transform:uppercase; }
        .qc-hero { padding: 34px; border:1px solid #7046a8; border-radius:22px; background:linear-gradient(115deg,rgba(105,45,160,.34),rgba(17,24,48,.92) 70%); box-shadow:0 0 34px rgba(168,85,247,.12); margin:8px 0 22px; }
        .qc-hero h1 { color:#ffffff; font-size:clamp(2.3rem,5vw,4rem); margin:.25rem 0; }
        .qc-hero p { color:#d1c8e8; max-width:760px; font-size:1.05rem; }
        .qc-card { height:100%; padding:22px; border-radius:17px; border:1px solid #59418a; background:linear-gradient(145deg,#21183c,#12172b); box-shadow:0 0 20px rgba(168,85,247,.08); }
        .qc-card .num { color:#c7ff3d; font:500 .78rem 'DM Mono',monospace; }
        .qc-card h3 { color:#ffffff; margin:.45rem 0; font-size:1.15rem; }
        .qc-card p { color:#c5b9e8; font-size:.92rem; min-height:58px; }
        .qc-tag { display:inline-block; padding:4px 9px; border:1px solid #8b5cf6; border-radius:99px; color:#c7ff3d; background:#251943; font:.72rem 'DM Mono',monospace; }
        .stCaption, [data-testid="stCaptionContainer"] { color:#a99bc9; }
        [data-testid="stAlert"] { border-radius:12px; }
        [data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #59418a; border-radius:12px; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.sidebar:
        st.markdown("## 🔐 Q-CRYPTONIX")
        st.caption("QUANTUM SECURITY RESEARCH LAB")
        st.divider()
        for key in (
            "home", "simulator", "visual", "eve", "research", "methodology",
            "distillation", "channel", "state", "bell", "reconciliation",
            "network", "diagnostics", "reports",
        ):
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

