"""Q-Cryptonix Streamlit multipage application entry point."""
from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Q-Cryptonix | Quantum Security Research Lab",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/0_Home.py", title="Home", icon="🏠", default=True),
    st.Page("pages/1_BB84_Simulator.py", title="BB84 Simulator", icon="🔐"),
    st.Page("pages/2_Visual_Entropy_Lab.py", title="Visual Entropy Lab", icon="🎞️"),
    st.Page("pages/3_Eve_Attack_Lab.py", title="Eve Attack Lab", icon="🛡️"),
    st.Page("pages/4_Statistical_Research.py", title="Statistical Research", icon="📊"),
    st.Page("pages/5_Protocol_Methodology.py", title="Protocol & Methodology", icon="📘"),
]

# Register every page explicitly. This avoids runtime PageNotFound errors
# when navigating from Streamlit Community Cloud.
# The sidebar navigation is rendered once, manually, below the project branding.
# This avoids Streamlit's automatic navigation appearing above the brand.
navigation = st.navigation(pages, position="hidden")
navigation.run()
