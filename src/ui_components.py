"""Reusable Streamlit/HTML building blocks for the IPL Crunch 26 dashboard.

These helpers emit HTML strings to be rendered via `st.markdown(..., unsafe_allow_html=True)`.
None of them perform calculations — all values must be passed in pre-computed.
"""
from __future__ import annotations

from html import escape

import pandas as pd


# --- Hero & scope badge ---------------------------------------------------------
def hero(title: str, subtitle: str, scope_label: str) -> str:
    return f"""
<div class="hero-card">
  <div>
    <h1 class="hero-title">{escape(title)}</h1>
    <p class="hero-sub">{escape(subtitle)}</p>
  </div>
  <div class="scope-badge">{escape(scope_label)}</div>
</div>
"""


def scope_badge_inline(scope_label: str) -> str:
    return f'<span class="scope-badge">{escape(scope_label)}</span>'


# --- KPI cards ------------------------------------------------------------------
def kpi_card(icon: str, label: str, value: str, hint: str = "") -> str:
    return f"""
<div class="kpi-card">
  <div class="kpi-icon">{icon}</div>
  <div class="kpi-label">{escape(label)}</div>
  <div class="kpi-value">{value}</div>
  <div class="kpi-hint">{escape(hint)}</div>
</div>
"""


def kpi_grid(cards: list[str]) -> str:
    return '<div class="kpi-grid">' + "".join(cards) + "</div>"


# --- Section card open/close ----------------------------------------------------
def section_open(title_html: str, subtitle: str = "") -> str:
    sub = f'<div class="section-sub">{escape(subtitle)}</div>' if subtitle else ""
    return f"""
<div class="section-card">
  <div class="section-title">{title_html}</div>
  {sub}
"""


def section_close() -> str:
    return "</div>"


def badge(text: str, kind: str = "") -> str:
    classes = "badge"
    if kind == "amber":
        classes += " badge-amber"
    elif kind == "green":
        classes += " badge-green"
    elif kind == "soft":
        classes += " badge-soft"
    return f'<span class="{classes}">{escape(text)}</span>'


# --- Insight callout (one-liner under hero) ------------------------------------
def insight_callout(html_inner: str) -> str:
    return f'<div class="insight-callout">💡 {html_inner}</div>'


# --- Result / Meaning / Takeaway block -----------------------------------------
def rmt_block(result_html: str, meaning_html: str, takeaway_html: str) -> str:
    return f"""
<div class="rmt-grid">
  <div class="rmt-cell"><div class="rmt-label">Result</div>
    <div class="rmt-text">{result_html}</div></div>
  <div class="rmt-cell"><div class="rmt-label">Meaning</div>
    <div class="rmt-text">{meaning_html}</div></div>
  <div class="rmt-cell"><div class="rmt-label">Judge takeaway</div>
    <div class="rmt-text">{takeaway_html}</div></div>
</div>
"""


# --- Story trio (Chart 2: What happened / Why it matters / What surprised us) --
def story_trio(happened_html: str, matters_html: str, surprised_html: str) -> str:
    return f"""
<div class="story-grid">
  <div class="story-cell"><h5>What happened?</h5><p>{happened_html}</p></div>
  <div class="story-cell"><h5>Why does it matter?</h5><p>{matters_html}</p></div>
  <div class="story-cell"><h5>What surprised us?</h5><p>{surprised_html}</p></div>
</div>
"""


# --- Rank table for top-5 players ----------------------------------------------
def rank_table(df: pd.DataFrame, name_col: str, value_col: str, value_fmt: str = "{:,}") -> str:
    """Render a top-N table with #1 highlighted and inline mini bars."""
    if df.empty:
        return "<em>No data.</em>"
    vmax = float(df[value_col].max()) or 1.0
    rows = []
    for i, row in enumerate(df.itertuples(index=False), 1):
        name = getattr(row, name_col)
        val = getattr(row, value_col)
        width_pct = max(2.0, 100.0 * float(val) / vmax)
        rank_cls = "rank-1" if i == 1 else f"rank-{i}"
        formatted = value_fmt.format(val)
        rows.append(
            f"""
<tr class="{rank_cls}">
  <td><span class="rank-pill">#{i}</span></td>
  <td>
    <div style="display:flex; flex-direction:column; gap:6px;">
      <div style="font-weight:700;">{escape(str(name))}</div>
      <div class="rank-bar-track">
        <div class="rank-bar-fill" style="width:{width_pct:.1f}%;"></div>
      </div>
    </div>
  </td>
  <td>{formatted}</td>
</tr>
"""
        )
    return '<table class="rank-table">' + "".join(rows) + "</table>"


# --- Advantage badge for the toss chart ----------------------------------------
def advantage_badge(label: str) -> str:
    kind = "adv-small"
    if "Strong" in label:
        kind = "adv-strong"
    elif "Moderate" in label:
        kind = "adv-mod"
    return f'<span class="adv-badge {kind}">{escape(label)}</span>'


def mini_stats_line(text_html: str) -> str:
    return f'<div class="mini-stats">{text_html}</div>'


# --- Surprising-finding hero card ----------------------------------------------
def surprise_hero(headline_html: str, why_html: str, strategy_html: str, evidence_html: str) -> str:
    return f"""
<div class="surprise-hero">
  <div class="surprise-headline">⚡ {headline_html}</div>
  <div class="surprise-grid">
    <div class="surprise-cell"><h4>Why this surprised us</h4><p>{why_html}</p></div>
    <div class="surprise-cell"><h4>What it says about IPL strategy</h4><p>{strategy_html}</p></div>
    <div class="surprise-cell"><h4>How the data supports it</h4><p>{evidence_html}</p></div>
  </div>
</div>
"""


# --- Executive Summary (3 large light cards) -----------------------------------
def executive_summary(toss_card: dict, phase_card: dict, players_card: dict) -> str:
    """Three large summary cards rendered above the KPI grid.

    Each card dict accepts: icon (str), label (str), value (str | safe HTML),
    sublabel (str | safe HTML), accent (one of "primary"/"amber"/"green").
    Value/sublabel may contain pre-formatted HTML (<b>, etc.) — render trusted.
    """
    def _card(c: dict) -> str:
        accent = c.get("accent", "primary")
        cls = "exec-card"
        if accent == "amber":
            cls += " exec-amber"
        elif accent == "green":
            cls += " exec-green"
        return f"""
<div class="{cls}">
  <div class="exec-icon">{c.get("icon", "")}</div>
  <div class="exec-label">{escape(c.get("label", ""))}</div>
  <div class="exec-value">{c.get("value", "")}</div>
  <div class="exec-sublabel">{c.get("sublabel", "")}</div>
</div>
"""
    return (
        '<div class="exec-summary">'
        + _card(toss_card) + _card(phase_card) + _card(players_card)
        + '</div>'
    )


# --- Why This Solution Works panel ---------------------------------------------
def why_panel(title: str, bullets: list[str]) -> str:
    """Light panel with a primary heading and a check-mark bullet list.
    Each bullet may contain pre-formatted HTML (<b>, <code>) — render trusted.
    """
    items = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""
<div class="why-panel">
  <h3 class="why-title">{escape(title)}</h3>
  <ul class="why-list">{items}</ul>
</div>
"""


# --- Why No ML card ------------------------------------------------------------
def no_ml_card(title: str, body_html: str) -> str:
    """Small explainer card with amber-accent left border. Body is rendered as HTML."""
    return f"""
<div class="no-ml-card">
  <div class="no-ml-title">{escape(title)}</div>
  <p class="no-ml-body">{body_html}</p>
</div>
"""
