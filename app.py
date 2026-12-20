"""Q-Cryptonix Streamlit multipage application entry point."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.dashboard import registered_pages

st.set_page_config(
    page_title="Q-CRYPTONIX | Quantum Security Research Lab",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# A single custom branded menu is rendered by dashboard.apply_branding().
navigation = st.navigation(registered_pages(), position="hidden")
navigation.run()
