"""ZimSovereign-AI institutional shell. Three screens, one local API."""

from __future__ import annotations

import streamlit as st

from services.api_client import check_health, get_public_config
from styles.theme import inject_claude_theme

st.set_page_config(
    page_title="ZimSovereign-AI · Sovereign Data & Model Infrastructure",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_claude_theme()

health = check_health()
config = get_public_config()
external_ai = bool(config.get("allow_external_ai", False))
boundary = "True" if external_ai else "False"

if health:
    node_label = "Local node online"
    pill_class = "pill-verified"
else:
    node_label = "Local node offline"
    pill_class = "pill-terracotta"

with st.sidebar:
    st.html(
        f"""
        <div class="sidebar-shell">
          <p class="claude-serif brand-name">ZimSovereign-AI</p>
          <p class="brand-kicker">National Data Beneficiation &amp; Sovereign AI Gateway</p>
          <div class="health-slot">
            <span class="status-pill {pill_class}">{node_label}</span>
            <p class="health-meta">ALLOW_EXTERNAL_AI: {boundary}</p>
            <p class="health-meta">Enforced at the local ingestion boundary.</p>
          </div>
        </div>
        """
    )

overview = st.Page(
    "pages/1_overview.py",
    title="Platform Overview",
    icon=":material/account_balance:",
    default=True,
)
pipeline = st.Page(
    "pages/2_live_pipeline.py",
    title="Privacy Gateway & CAIMEX",
    icon=":material/shield_lock:",
)
exchange = st.Page(
    "pages/3_models_and_exchange.py",
    title="Sovereign Models & Exchange",
    icon=":material/hub:",
)

navigation = st.navigation([overview, pipeline, exchange])
navigation.run()
