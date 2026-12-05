"""Executive landing page for the sovereign data plane."""

from __future__ import annotations

import streamlit as st

st.html(
    """
    <header class="masthead">
      <p class="kicker">Sovereign data infrastructure · Zimbabwe</p>
      <h1 class="claude-serif">Turn sensitive institutional records into sovereign intelligence—without surrendering data custody.</h1>
      <p class="lede">Zimbabwean hospitals, schools, banks, and SMEs digitize, clean, and redact records on the premises they already control. ALLOW_EXTERNAL_AI=false is enforced at ingestion, so raw files stay inside the institutional boundary. Sanitized records can be queried through CAIMEX with no personally identifiable information in the prompt, licensed as verified datasets that return royalties to the owning institution, and used to train Zimbabwe-fingerprinted models aligned with NDS2 and the National AI Strategy.</p>
    </header>
    """
)

primary, secondary = st.columns(2, gap="small", vertical_alignment="center")
with primary:
    if st.button(
        "Launch Live Technical Demo",
        type="primary",
        width="stretch",
        key="launch_demo",
    ):
        st.switch_page("pages/2_live_pipeline.py")
with secondary:
    if st.button(
        "Explore Sovereign Models & Data Exchange",
        type="secondary",
        width="stretch",
        key="explore_exchange",
    ):
        st.switch_page("pages/3_models_and_exchange.py")

st.html('<div style="height:1.75rem"></div>')

with st.container(border=True):
    custody, exposure, royalty, nds = st.columns(4, gap="medium")
    with custody:
        st.html(
            """
            <p class="kpi-value">100%</p>
            <p class="kpi-title">On-Premises Custody</p>
            <p class="kpi-note">Zero raw records leave the institutional perimeter.</p>
            """
        )
    with exposure:
        st.html(
            """
            <p class="kpi-value">0 Bytes</p>
            <p class="kpi-title">External PII Exposure</p>
            <p class="kpi-note">Deterministic local redaction prior to CAIMEX.</p>
            """
        )
    with royalty:
        st.html(
            """
            <p class="kpi-value">70 / 30</p>
            <p class="kpi-title">Institutional Royalty Split</p>
            <p class="kpi-note">70% of revenue returned to data-owning institutions.</p>
            """
        )
    with nds:
        st.html(
            """
            <p class="kpi-value">NDS2</p>
            <p class="kpi-title">Data Beneficiation Aligned</p>
            <p class="kpi-note">Refining raw local archives into national AI assets.</p>
            """
        )

st.html('<div style="height:2rem"></div>')
st.html('<h2 class="section-label">The sovereign flywheel</h2>')

gateway, caimex, exchange = st.columns(3, gap="medium", vertical_alignment="top")
with gateway:
    with st.container(border=True):
        st.html(
            """
            <p class="stage-index">01</p>
            <h3 class="stage-title">On-Premises Privacy Gateway</h3>
            <p class="stage-copy">Local document parsing for PDF, DOCX, CSV, and TXT, indigenous language detection for Shona, Ndebele, and English, and deterministic PII stripping to placeholders such as [PERSON_1], [ID_1], [PHONE_1], and [EMAIL_1] before any external model routing.</p>
            """
        )
with caimex:
    with st.container(border=True):
        st.html(
            """
            <p class="stage-index">02</p>
            <h3 class="stage-title">Safe CAIMEX Multi-Model Intelligence</h3>
            <p class="stage-copy">Sanitized zimsovereign.v1 structured payloads route into Econet's CAIMEX multi-model exchange for schema normalization, institutional analytics, and cross-industry workflows. The prompt window receives placeholders, not the original values.</p>
            """
        )
with exchange:
    with st.container(border=True):
        st.html(
            """
            <p class="stage-index">03</p>
            <h3 class="stage-title">Sovereign Model Training &amp; Royalty Exchange</h3>
            <p class="stage-copy">Institution-approved zero-PII corpora power the Sovereign Data Exchange for students, researchers, and AI startups, and fine-tune Zimbabwe-fingerprinted models that are published back onto CAIMEX.</p>
            """
        )

st.html('<div style="height:2rem"></div>')
st.html('<h2 class="section-label">Custody path</h2>')
st.html(
    """
    <div class="custody-flow" role="list">
      <article class="flow-node" role="listitem">
        <p class="flow-index">01</p>
        <h3 class="flow-title">Raw Institutional Archive [On-Prem]</h3>
      </article>
      <div class="flow-join" aria-hidden="true"></div>
      <article class="flow-node alt" role="listitem">
        <p class="flow-index">02</p>
        <h3 class="flow-title">Local Redaction &amp; Language Engine [ALLOW_EXTERNAL_AI=False]</h3>
      </article>
      <div class="flow-join" aria-hidden="true"></div>
      <article class="flow-node" role="listitem">
        <p class="flow-index">03</p>
        <h3 class="flow-title">Sanitized zimsovereign.v1 Artifact</h3>
      </article>
      <div class="flow-join" aria-hidden="true"></div>
      <article class="flow-node alt" role="listitem">
        <p class="flow-index">04</p>
        <h3 class="flow-title">CAIMEX Inference &amp; Sovereign Marketplace</h3>
      </article>
    </div>
    """
)
