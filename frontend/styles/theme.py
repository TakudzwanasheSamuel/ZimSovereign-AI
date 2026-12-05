"""Claude editorial theme for the ZimSovereign Streamlit shell."""

from __future__ import annotations

import streamlit as st

_FONT_HREF = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600"
    "&family=JetBrains+Mono:wght@400;500"
    "&family=Newsreader:opsz,wght@6..72,500"
    "&display=swap"
)


def inject_claude_theme() -> None:
    """Load Newsreader, Inter, and JetBrains Mono, then apply the editorial surface."""
    st.html(
        f"""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{_FONT_HREF}">
<style>
  :root {{
    --ink: #141413;
    --umber: #6B6860;
    --parchment: #F9F8F6;
    --cream: #F0EEEA;
    --paper: #FFFFFF;
    --hairline: #E5E2DC;
    --terracotta: #D97757;
    --terracotta-press: #C15F3C;
    --token-bg: #FDF2EE;
    --token-border: #F3D1C6;
    --token-ink: #9A3412;
    --verified: #2E6F40;
  }}

  html, body, .stApp, [data-testid="stAppViewContainer"] {{
    background: var(--parchment);
    color: var(--ink);
    font-family: "Inter", -apple-system, sans-serif;
  }}

  .stApp h1,
  .stApp h2,
  .claude-serif {{
    font-family: "Newsreader", Georgia, serif !important;
    font-weight: 500 !important;
    letter-spacing: -0.02em;
    color: var(--ink);
  }}

  .stApp h3,
  .stApp p,
  .stApp label,
  .stApp button,
  .stApp input,
  .stApp textarea,
  .stApp li,
  [data-testid="stWidgetLabel"],
  [data-testid="stCaptionContainer"],
  [data-testid="stMarkdownContainer"] {{
    font-family: "Inter", -apple-system, sans-serif;
    color: var(--ink);
  }}

  [data-testid="stCaptionContainer"],
  .muted,
  .brand-kicker,
  .health-meta {{
    color: var(--umber) !important;
  }}

  code, pre, kbd, samp,
  .stCode, .stCode code,
  [data-testid="stJson"],
  [data-testid="stCode"],
  .pii-token {{
    font-family: "JetBrains Mono", ui-monospace, monospace !important;
  }}

  [data-testid="stMetricValue"] {{
    font-family: "Newsreader", Georgia, serif !important;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    color: var(--ink);
    min-height: 2.4rem;
  }}

  [data-testid="stMetricLabel"] {{
    font-family: "Inter", -apple-system, sans-serif;
    color: var(--umber);
  }}

  [data-testid="stVerticalBlockBorderWrapper"] {{
    background: var(--paper) !important;
    border: 1px solid var(--hairline) !important;
    border-radius: 12px !important;
    box-shadow: none !important;
  }}

  [data-testid="stSidebar"] {{
    background: var(--cream) !important;
    border-right: 1px solid var(--hairline);
    box-shadow: none !important;
  }}

  [data-testid="stSidebar"] > div:first-child {{
    display: flex;
    flex-direction: column;
  }}

  [data-testid="stSidebarUserContent"] {{
    order: 1;
    display: flex;
    flex-direction: column;
  }}

  [data-testid="stSidebarNav"] {{
    order: 2;
    padding-top: 0.25rem;
  }}

  .sidebar-shell {{
    order: 1;
    min-height: 9.5rem;
    padding: 0.15rem 0.15rem 0.25rem;
  }}

  .brand-name {{
    margin: 0;
    font-size: 1.45rem;
    line-height: 1.15;
    color: var(--ink);
  }}

  .brand-kicker {{
    margin: 0.4rem 0 0;
    font-family: "Inter", -apple-system, sans-serif;
    font-size: 0.78rem;
    line-height: 1.4;
    max-width: 16rem;
  }}

  .health-slot {{
    min-height: 4.75rem;
    margin-top: 0.85rem;
    padding-top: 0.75rem;
    border-top: 1px solid var(--hairline);
  }}

  .health-meta {{
    margin: 0.35rem 0 0;
    font-size: 0.75rem;
    line-height: 1.35;
  }}

  button[kind="primary"],
  [data-testid="stBaseButton-primary"] {{
    background: var(--terracotta) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--terracotta) !important;
    border-radius: 8px !important;
    box-shadow: none !important;
    transition: background-color 120ms ease-out;
  }}

  button[kind="primary"]:hover,
  [data-testid="stBaseButton-primary"]:hover {{
    background: var(--terracotta-press) !important;
    border-color: var(--terracotta-press) !important;
    color: #FFFFFF !important;
  }}

  button[kind="secondary"],
  [data-testid="stBaseButton-secondary"] {{
    background: var(--paper) !important;
    color: var(--ink) !important;
    border: 1px solid var(--hairline) !important;
    border-radius: 8px !important;
    box-shadow: none !important;
    transition: background-color 120ms ease-out;
  }}

  button[kind="secondary"]:hover,
  [data-testid="stBaseButton-secondary"]:hover {{
    background: var(--cream) !important;
    color: var(--ink) !important;
    border-color: var(--hairline) !important;
  }}

  .status-pill {{
    display: inline-flex;
    align-items: center;
    min-height: 1.5rem;
    padding: 0.15rem 0.55rem;
    border-radius: 999px;
    border: 1px solid transparent;
    font-family: "Inter", -apple-system, sans-serif;
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.01em;
    line-height: 1.2;
  }}

  .pill-verified {{
    color: var(--verified);
    border-color: #C9DCCF;
    background: #F3F7F4;
  }}

  .pill-terracotta {{
    color: var(--terracotta);
    border-color: var(--token-border);
    background: var(--token-bg);
  }}

  .pill-neutral {{
    color: var(--umber);
    border-color: var(--hairline);
    background: var(--paper);
  }}

  .pii-token {{
    display: inline-block;
    padding: 0.05rem 0.35rem;
    border-radius: 6px;
    background: var(--token-bg);
    border: 1px solid var(--token-border);
    color: var(--token-ink);
    font-size: 0.85em;
    line-height: 1.4;
  }}

  .page-slot {{
    min-height: 12rem;
  }}

  .page-slot h1 {{
    margin: 0 0 0.5rem;
    font-size: 2.4rem;
    line-height: 1.1;
  }}

  .page-slot p {{
    margin: 0;
    max-width: 38rem;
    font-size: 1rem;
    line-height: 1.5;
  }}

  .kicker {{
    margin: 0 0 0.85rem;
    font-family: "Inter", -apple-system, sans-serif;
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--umber);
  }}

  .masthead h1,
  .pipeline-title {{
    margin: 0;
    max-width: 16em;
    font-size: 3.05rem;
    line-height: 1.05;
  }}

  .lede {{
    max-width: 44rem;
    margin: 1rem 0 0;
    min-height: 6.6rem;
    color: var(--umber);
    font-size: 1.05rem;
    line-height: 1.6;
  }}

  .section-label {{
    margin: 0 0 0.75rem;
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.7rem;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: var(--ink);
  }}

  .kpi-value {{
    margin: 0;
    min-height: 2.6rem;
    font-family: "Newsreader", Georgia, serif;
    font-size: 2rem;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    line-height: 1.1;
    color: var(--ink);
  }}

  .kpi-title {{
    margin: 0.35rem 0 0;
    font-size: 0.95rem;
    font-weight: 500;
    line-height: 1.35;
    color: var(--ink);
  }}

  .kpi-note {{
    margin: 0.35rem 0 0;
    min-height: 3rem;
    font-size: 0.84rem;
    line-height: 1.45;
    color: var(--umber);
  }}

  .stage-index {{
    margin: 0;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    color: var(--terracotta);
  }}

  .stage-title {{
    margin: 0.4rem 0 0;
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.35rem;
    font-weight: 500;
    letter-spacing: -0.02em;
    line-height: 1.2;
    color: var(--ink);
  }}

  .stage-copy {{
    margin: 0.7rem 0 0;
    min-height: 9.5rem;
    font-size: 0.95rem;
    line-height: 1.55;
    color: var(--ink);
  }}

  .custody-flow {{
    display: flex;
    align-items: stretch;
    min-height: 9.5rem;
  }}

  .flow-node {{
    flex: 1 1 0;
    min-height: 8.5rem;
    padding: 1rem 1rem 1.1rem;
    background: var(--paper);
    border: 1px solid var(--hairline);
    border-radius: 12px;
  }}

  .flow-node.alt {{
    background: var(--cream);
  }}

  .flow-index {{
    margin: 0;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 0.72rem;
    letter-spacing: 0.06em;
    color: var(--terracotta);
  }}

  .flow-title {{
    margin: 0.45rem 0 0;
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.15rem;
    font-weight: 500;
    letter-spacing: -0.02em;
    line-height: 1.25;
    color: var(--ink);
  }}

  .flow-join {{
    flex: 0 0 1.6rem;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .flow-join::before {{
    content: "";
    width: 0.7rem;
    height: 1px;
    background: var(--terracotta);
  }}

  .flow-join::after {{
    content: "";
    width: 0;
    height: 0;
    border-top: 4px solid transparent;
    border-bottom: 4px solid transparent;
    border-left: 6px solid var(--terracotta);
  }}

  .pill-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    min-height: 2rem;
    margin-top: 0.9rem;
  }}

  .custody-sheet {{
    box-sizing: border-box;
    min-height: 18rem;
    padding: 1.1rem 1.15rem;
    background: var(--paper);
    border: 1px solid var(--hairline);
    border-radius: 12px;
    color: var(--ink);
    font-size: 0.95rem;
    line-height: 1.65;
  }}

  .prose-sheet {{
    white-space: pre-wrap;
  }}

  .artifact-bar {{
    display: flex;
    align-items: center;
    box-sizing: border-box;
    min-height: 2.4rem;
    margin: -1rem -1rem 0.85rem;
    padding: 0.55rem 1rem;
    background: var(--cream);
    border-bottom: 1px solid var(--hairline);
    border-radius: 11px 11px 0 0;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 0.75rem;
    color: var(--ink);
  }}

  .empty-copy {{
    margin: 0;
    max-width: 40rem;
    color: var(--umber);
    font-size: 0.95rem;
    line-height: 1.55;
  }}

  .panel-label {{
    margin: 0 0 0.65rem;
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.25rem;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: var(--ink);
  }}

  .act-rule {{
    height: 0;
    margin: 2.25rem 0;
    border: 0;
    border-top: 1px solid var(--hairline);
  }}

  .model-domain {{
    margin: 0.35rem 0 0;
    min-height: 1.25rem;
    color: var(--umber);
    font-size: 0.84rem;
    font-style: italic;
    line-height: 1.4;
  }}

  .model-copy {{
    margin: 0.7rem 0 0.35rem;
    min-height: 7.25rem;
    font-size: 0.95rem;
    line-height: 1.55;
    color: var(--ink);
  }}

  .meta-row {{
    display: flex;
    justify-content: space-between;
    gap: 0.75rem;
    min-height: 1.65rem;
    margin-top: 0.35rem;
    font-size: 0.8rem;
    line-height: 1.35;
  }}

  .meta-key {{
    color: var(--umber);
  }}

  .meta-val {{
    font-family: "JetBrains Mono", ui-monospace, monospace;
    color: var(--ink);
    text-align: right;
  }}

  .meta-val.lift {{
    color: var(--terracotta);
  }}

  @media (max-width: 900px) {{
    .masthead h1,
    .pipeline-title {{
      font-size: 2.2rem;
    }}

    .custody-flow {{
      flex-direction: column;
      gap: 0.35rem;
    }}

    .flow-join {{
      flex-basis: 1.1rem;
      transform: rotate(90deg);
    }}
  }}

  [data-testid="stHeader"] {{
    background: transparent;
  }}

  [data-testid="stToolbar"] {{
    display: none;
  }}

  footer {{
    display: none;
  }}

  .stApp [data-testid="stDecoration"] {{
    background: var(--terracotta);
  }}
</style>
        """,
    )
