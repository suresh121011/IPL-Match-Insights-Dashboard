"""Hybrid Sports Analytics Studio theme.

- Navy shell (page background, sidebar, hero) keeps the premium IPL/stadium feel.
- Light chart cards (white / off-white) maximise judge readability for non-data
  audiences — dark navy text on light surfaces, accent colours unchanged.

Public surface preserved for backward compatibility:
- COLORS dict (all original keys retained; new light-theme keys appended)
- dark_plotly_template() → still returns the dark template
- register_template(name="ipl_dark") → still works for callers passing only
  the legacy default; now dispatches to the right factory by name.

New surface:
- light_plotly_template() → returns the light template used by all charts.
"""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio


# --- Color tokens ----------------------------------------------------------------
COLORS = {
    # Navy shell (page bg, sidebar, hero)
    "bg_deep":      "#0A1628",
    "bg_mid":       "#142847",
    "bg_lift":      "#1B3460",
    "ink":          "#FFFFFF",          # heading text for navy areas
    "muted":        "#B8C4D9",          # muted text for navy regions
    # Accents (unchanged — used everywhere)
    "primary":      "#3DA9FC",          # electric blue
    "winning":      "#06D6A0",          # green
    "losing":       "#FF7B54",          # coral / orange
    "accent":       "#FFD166",          # amber / gold (decisive / highlight)
    "bowler":       "#FF6B9D",          # pink (top bowlers)
    # Legacy dark-card surfaces (still referenced by the hero / surprise hero / sidebar)
    "glass_bg":     "rgba(255,255,255,0.05)",
    "glass_border": "rgba(255,255,255,0.10)",
    "card_shadow":  "0 10px 30px rgba(0,0,0,0.35)",
    # NEW — light chart-card palette
    "light_bg":         "#F7F9FC",     # page-card neutral
    "card_bg":          "#FFFFFF",     # primary chart-card surface
    "card_border":      "#E5EBF5",     # 1px hairline border
    "card_shadow_light":"0 6px 24px rgba(20, 40, 71, 0.10)",
    "text_dark":        "#142847",     # primary dark text on light cards (headings)
    "text_slate":       "#334155",     # secondary text on light cards (body)
    "text_muted_light": "#64748B",     # hint / footnote text on light cards
    "soft_cell_bg":     "#F7F9FC",     # rmt / story sub-cell background
    # Navy-side text (used for sidebar / hero / surprise hero) — matches
    # foreground / muted-foreground tokens from a Tailwind-style dark theme.
    "navy_ink":         "#FFFFFF",     # foreground — bright white on navy
    "navy_body":        "#E8EEF8",     # body / slate-100 on navy
    "navy_muted":       "#B8C4D9",     # slate-300 — muted-foreground on navy
}


# --- The big CSS block ----------------------------------------------------------
CSS = f"""
<style>
:root {{
  --bg-deep: {COLORS['bg_deep']};
  --bg-mid:  {COLORS['bg_mid']};
  --bg-lift: {COLORS['bg_lift']};
  --ink:     {COLORS['ink']};
  --muted:   {COLORS['muted']};
  --primary: {COLORS['primary']};
  --winning: {COLORS['winning']};
  --losing:  {COLORS['losing']};
  --accent:  {COLORS['accent']};
  --bowler:  {COLORS['bowler']};
  --glass-bg: {COLORS['glass_bg']};
  --glass-bd: {COLORS['glass_border']};
  --card-shadow: {COLORS['card_shadow']};
  /* Light chart cards */
  --light-bg: {COLORS['light_bg']};
  --card-bg:  {COLORS['card_bg']};
  --card-bd:  {COLORS['card_border']};
  --card-sh:  {COLORS['card_shadow_light']};
  --text-dark:  {COLORS['text_dark']};
  --text-slate: {COLORS['text_slate']};
  --text-mute:  {COLORS['text_muted_light']};
  --soft-cell:  {COLORS['soft_cell_bg']};
  /* Navy-side text */
  --navy-body:  {COLORS['navy_body']};
  --navy-muted: {COLORS['navy_muted']};
}}

html, body, [class*="css"] {{
  font-family: 'Inter', 'Segoe UI', system-ui, Arial, sans-serif !important;
}}

/* === DEFAULT TEXT COLOR =========================================================
   The page background is dark navy, so the DEFAULT text colour for every text
   element on the page is var(--navy-body).
   Headings use var(--navy-ink).

   Light cards re-override to var(--text-dark) or var(--text-slate) further down. */
html, body, .stApp,
.stMarkdown, .stMarkdown *,
.stText, .stText *,
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
[data-testid="stVerticalBlock"], [data-testid="stHorizontalBlock"],
[data-testid="stAppViewContainer"],
p, span, li, ul, ol, label, a, em, strong, small, code, pre, div {{
  color: var(--navy-body);
}}

h1, h2, h3, h4, h5, h6 {{
  color: var(--navy-ink);
}}

.stApp {{
  background:
    radial-gradient(ellipse 80% 50% at 50% -10%, rgba(61,169,252,0.18) 0%, rgba(0,0,0,0) 60%),
    linear-gradient(180deg, var(--bg-deep) 0%, var(--bg-mid) 50%, var(--bg-deep) 100%) !important;
}}

section.main > div.block-container {{
  padding-top: 1.0rem;
  padding-bottom: 3rem;
  max-width: 1320px;
}}

/* Selectbox / dropdown — keep dark-themed (sits in sidebar) */
section[data-testid="stSidebar"] [data-baseweb="select"] > div {{ background: var(--glass-bg) !important; color: var(--ink) !important; border-color: var(--glass-bd) !important; }}
section[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: var(--ink) !important; }}

/* BaseWeb popover / listbox is portaled to <body>, so it is NOT a descendant
   of the sidebar. The whole app is dark-navy, so style the popover as a dark
   surface with light text — readable in both light- and dark-mode browsers. */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] [data-baseweb="menu"],
[data-baseweb="popover"] [role="listbox"] {{
  background: #122544 !important;
  border: 1px solid rgba(255,255,255,0.10) !important;
  border-radius: 10px !important;
  box-shadow: 0 10px 30px rgba(0,0,0,0.45) !important;
}}
[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
[role="listbox"] *,
[role="listbox"] [role="option"],
[role="listbox"] [role="option"] * {{
  color: var(--ink) !important;
  background-color: transparent !important;
}}
[role="listbox"] [role="option"][aria-selected="true"],
[role="listbox"] [role="option"]:hover {{
  background-color: rgba(61,169,252,0.20) !important;
  color: var(--ink) !important;
}}

/* Top header / nav bar */
header[data-testid="stHeader"] {{
  background: rgba(10,22,40,0.65) !important;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-bottom: 1px solid rgba(255,255,255,0.06);
}}
header[data-testid="stHeader"] * {{ color: var(--ink) !important; fill: var(--ink) !important; }}
[data-testid="stToolbar"] * {{ color: var(--ink) !important; fill: var(--ink) !important; }}
[data-testid="stStatusWidget"] * {{ color: var(--ink) !important; }}

/* --- Sidebar (navy) --- */
section[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0a1628 0%, #122544 100%) !important;
  border-right: 1px solid rgba(255,255,255,0.06);
}}
section[data-testid="stSidebar"] * {{ color: var(--ink) !important; }}
section[data-testid="stSidebar"] svg {{ fill: var(--ink) !important; }}
section[data-testid="stSidebar"] .stRadio label,
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stToggle label {{ color: var(--muted) !important; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700; }}
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label p {{ color: var(--ink) !important; font-size: 0.98rem; text-transform: none; letter-spacing: 0; font-weight: 600; }}

/* Reset / regular buttons */
.stButton button {{
  background: linear-gradient(135deg, rgba(61,169,252,0.22) 0%, rgba(61,169,252,0.08) 100%) !important;
  color: var(--ink) !important;
  border: 1px solid rgba(61,169,252,0.45) !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  padding: 9px 14px !important;
  box-shadow: 0 4px 14px rgba(61,169,252,0.15) !important;
  transition: transform 0.12s ease, background 0.12s ease !important;
}}
.stButton button:hover {{
  background: linear-gradient(135deg, rgba(61,169,252,0.32) 0%, rgba(61,169,252,0.14) 100%) !important;
  transform: translateY(-1px) !important;
}}
.stButton button p, .stButton button span, .stButton button div {{ color: var(--ink) !important; }}

/* --- Hero (navy + amber accent — UNCHANGED) --- */
.hero-card {{
  background: var(--glass-bg);
  border: 1px solid var(--glass-bd);
  border-radius: 22px;
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 26px 30px;
  margin: 0.4rem 0 0.6rem 0;
  box-shadow: var(--card-shadow);
  display: flex; align-items: center; justify-content: space-between; gap: 20px;
  position: relative; overflow: hidden;
}}
.hero-card::before {{
  content:""; position:absolute; right:-60px; top:-60px; width:240px; height:240px;
  border-radius:50%;
  background: radial-gradient(circle, rgba(255,209,102,0.18) 0%, rgba(255,209,102,0) 70%);
}}
.hero-title {{ font-size: 2.2rem; font-weight: 800; color: var(--ink); margin: 0; letter-spacing: -0.02em; line-height: 1.1; }}
.hero-sub   {{ color: var(--muted); font-size: 1.04rem; margin: 8px 0 0 0; max-width: 760px; }}

.scope-badge {{
  display: inline-flex; align-items: center; gap: 8px;
  background: linear-gradient(135deg, rgba(255,209,102,0.22) 0%, rgba(255,209,102,0.06) 100%);
  border: 1px solid rgba(255,209,102,0.45);
  color: var(--accent);
  font-size: 0.92rem; font-weight: 800;
  padding: 9px 16px; border-radius: 999px; letter-spacing: 0.04em;
  white-space: nowrap;
  box-shadow: 0 4px 16px rgba(255,209,102,0.10);
}}
.scope-badge::before {{ content:"●"; color: var(--accent); font-size: 0.7rem; }}

/* Caption (dataset note) — default sits on navy → light muted blue.
   Captions INSIDE light cards are re-targeted further down with high specificity. */
.stCaption, [data-testid="stCaption"], .stMarkdown small {{ color: var(--navy-muted) !important; }}

/* --- Executive Summary (3 large light cards) --- */
.exec-summary {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin: 0.6rem 0 1.0rem 0;
}}
@media (max-width: 900px) {{ .exec-summary {{ grid-template-columns: 1fr; }} }}

.exec-card {{
  background: var(--card-bg);
  border: 1px solid var(--card-bd);
  border-radius: 18px;
  padding: 18px 22px;
  box-shadow: var(--card-sh);
  position: relative; overflow: hidden;
  border-left: 5px solid var(--primary);
  transition: transform 0.12s ease, box-shadow 0.12s ease;
}}
.exec-card:hover {{ transform: translateY(-2px); box-shadow: 0 12px 32px rgba(20,40,71,0.14); }}
.exec-card.exec-amber {{ border-left-color: var(--accent); }}
.exec-card.exec-green {{ border-left-color: var(--winning); }}
.exec-icon {{ font-size: 1.6rem; margin-bottom: 4px; }}
.exec-label {{ color: var(--text-slate); font-size: 0.78rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px; }}
.exec-value {{ color: var(--text-dark); font-size: 1.7rem; font-weight: 800; line-height: 1.15; margin: 2px 0 6px 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-variant-numeric: tabular-nums; }}
.exec-sublabel {{ color: var(--text-slate); font-size: 0.95rem; line-height: 1.35; }}

/* --- KPI grid (7 light cards, responsive) --- */
.kpi-grid {{
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 12px;
  margin: 0.2rem 0 1.0rem 0;
}}
@media (max-width: 1200px) {{ .kpi-grid {{ grid-template-columns: repeat(4, 1fr); }} }}
@media (max-width: 700px)  {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}

.kpi-card {{
  background: var(--card-bg);
  border: 1px solid var(--card-bd);
  border-radius: 14px;
  padding: 14px 14px 12px 14px;
  box-shadow: var(--card-sh);
  position: relative;
  transition: transform 0.12s ease, box-shadow 0.12s ease;
}}
.kpi-card:hover {{ transform: translateY(-2px); box-shadow: 0 10px 26px rgba(20,40,71,0.13); }}
.kpi-icon  {{ font-size: 1.05rem; margin-bottom: 2px; }}
.kpi-label {{ color: var(--text-slate); font-size: 0.70rem; text-transform: uppercase; letter-spacing: 0.07em; font-weight: 800; }}
.kpi-value {{ color: var(--text-dark); font-size: 1.42rem; font-weight: 800; margin-top: 4px; line-height: 1.1;
              white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-variant-numeric: tabular-nums; }}
.kpi-hint  {{ color: var(--text-mute); font-size: 0.78rem; margin-top: 3px; }}

/* --- Section / chart card (light surface for charts + explanations) --- */
.section-card {{
  background: var(--card-bg);
  border: 1px solid var(--card-bd);
  border-radius: 18px;
  padding: 20px 24px 14px 24px;
  box-shadow: var(--card-sh);
  margin-bottom: 1.2rem;
}}
.section-title {{ color: var(--text-dark); font-size: 1.32rem; font-weight: 800; margin: 0 0 4px 0;
                  display: flex; align-items: center; gap: 10px; flex-wrap: wrap; row-gap: 6px; }}
.section-sub   {{ color: var(--text-slate); font-size: 0.98rem; margin-bottom: 14px; }}

/* Plotly chart inside section-card sits on white; no extra bg needed */
.section-card .js-plotly-plot, .section-card .stPlotlyChart {{ background: transparent; }}

/* --- Badges (work on light cards) --- */
.badge {{
  display: inline-block;
  background: rgba(61,169,252,0.14);
  color: var(--primary);
  font-size: 0.72rem; font-weight: 800;
  padding: 4px 10px; border-radius: 999px;
  letter-spacing: 0.06em;
  border: 1px solid rgba(61,169,252,0.45);
}}
.badge-amber {{ background: rgba(255,209,102,0.20); color: #b88200; border-color: rgba(255,209,102,0.55); }}
.badge-green {{ background: rgba(6,214,160,0.16);   color: #028b69; border-color: rgba(6,214,160,0.45); }}
.badge-soft  {{ background: rgba(20,40,71,0.06);    color: var(--text-slate); border-color: rgba(20,40,71,0.15); }}

/* --- Insight callout (amber tint on light surface) --- */
.insight-callout {{
  background: linear-gradient(135deg, rgba(255,209,102,0.22) 0%, rgba(255,123,84,0.10) 100%);
  border: 1px solid rgba(255,209,102,0.45);
  border-left: 5px solid var(--accent);
  border-radius: 14px;
  padding: 16px 20px;
  font-size: 1.08rem; line-height: 1.55;
  color: var(--text-dark);
  box-shadow: 0 6px 22px rgba(255,209,102,0.10);
  margin-bottom: 1.0rem;
}}
.insight-callout b, .insight-callout strong {{ color: #b88200; }}

/* --- RMT (Result / Meaning / Takeaway) blocks --- */
.rmt-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 10px; margin-bottom: 4px; }}
@media (max-width: 900px) {{ .rmt-grid {{ grid-template-columns: 1fr; }} }}
.rmt-cell {{
  background: var(--soft-cell);
  border: 1px solid var(--card-bd);
  border-radius: 12px;
  padding: 14px 18px;
  color: var(--text-dark);
  font-size: 0.97rem; line-height: 1.55;
}}
.rmt-label {{ font-weight: 800; color: var(--primary); font-size: 0.74rem; letter-spacing: 0.08em; text-transform: uppercase; }}
.rmt-text  {{ margin-top: 6px; color: var(--text-dark); }}

/* --- Story trio (Chart 2: What happened / Why / What surprised) --- */
.story-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 14px 0 4px 0; }}
@media (max-width: 900px) {{ .story-grid {{ grid-template-columns: 1fr; }} }}
.story-cell {{
  background: var(--soft-cell);
  border: 1px solid var(--card-bd);
  border-radius: 12px;
  padding: 14px 18px;
  color: var(--text-dark);
  font-size: 0.97rem; line-height: 1.5;
}}
.story-cell h5 {{ color: #028b69; font-size: 0.78rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; margin: 0 0 5px 0; }}
.story-cell p  {{ margin: 0; color: var(--text-dark); }}

/* --- Rank table (top-5) — light variant --- */
.rank-table {{ width: 100%; border-collapse: separate; border-spacing: 0 8px; margin-top: 6px; }}
.rank-table td {{ padding: 12px 14px; background: var(--soft-cell); border-top: 1px solid var(--card-bd); border-bottom: 1px solid var(--card-bd); color: var(--text-dark); }}
.rank-table td:first-child {{ border-left: 1px solid var(--card-bd); border-top-left-radius: 12px; border-bottom-left-radius: 12px; width: 56px; text-align: center; }}
.rank-table td:last-child  {{ border-right: 1px solid var(--card-bd); border-top-right-radius: 12px; border-bottom-right-radius: 12px; text-align: right; font-weight: 800; }}
.rank-table tr.rank-1 td {{ background: rgba(255,209,102,0.18); border-color: rgba(255,209,102,0.5); }}
.rank-table tr.rank-1 td:first-child {{ color: #b88200; }}
.rank-pill {{ display: inline-block; padding: 4px 9px; border-radius: 999px; font-weight: 800; font-size: 0.82rem; background: rgba(20,40,71,0.08); color: var(--text-slate); }}
.rank-table tr.rank-1 .rank-pill {{ background: rgba(255,209,102,0.35); color: #b88200; }}
.rank-bar-track {{ height: 7px; background: rgba(20,40,71,0.10); border-radius: 999px; overflow: hidden; }}
.rank-bar-fill  {{ height: 100%; background: linear-gradient(90deg, var(--primary) 0%, rgba(61,169,252,0.55) 100%); }}
.rank-1 .rank-bar-fill {{ background: linear-gradient(90deg, #FFC54D 0%, #FFD166 100%); }}

/* --- Surprising-finding hero card (premium navy + amber gradient — keep dark for impact) --- */
.surprise-hero {{
  background: linear-gradient(135deg, rgba(20,40,71,0.96) 0%, rgba(27,52,96,0.96) 100%);
  border: 1px solid rgba(255,209,102,0.45);
  border-radius: 22px;
  padding: 26px 30px;
  margin: 0.6rem 0 1.0rem 0;
  box-shadow: 0 14px 40px rgba(20,40,71,0.30);
  position: relative; overflow: hidden;
}}
.surprise-hero::before {{
  content:""; position:absolute; right:-80px; top:-80px; width:280px; height:280px; border-radius:50%;
  background: radial-gradient(circle, rgba(255,209,102,0.20) 0%, rgba(255,209,102,0) 70%);
}}
.surprise-headline {{ color: var(--ink); font-size: 1.35rem; font-weight: 800; line-height: 1.45; margin-bottom: 16px; position: relative; }}
.surprise-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 6px; position: relative; }}
@media (max-width: 900px) {{ .surprise-grid {{ grid-template-columns: 1fr; }} }}
.surprise-cell {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,209,102,0.20); border-radius: 12px; padding: 14px 16px; }}
.surprise-cell h4 {{ color: var(--accent); font-size: 0.85rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; margin: 0 0 6px 0; }}
.surprise-cell p {{ margin: 0; font-size: 0.95rem; line-height: 1.55; color: var(--ink); }}

/* --- Advantage badges (toss chart) --- */
.adv-badge {{
  display: inline-flex; align-items: center; gap: 8px;
  padding: 5px 12px; border-radius: 999px;
  font-size: 0.82rem; font-weight: 800;
  border: 1px solid;
}}
.adv-small   {{ background: rgba(20,40,71,0.06);   color: var(--text-slate);  border-color: rgba(20,40,71,0.18); }}
.adv-mod     {{ background: rgba(61,169,252,0.14); color: var(--primary);      border-color: rgba(61,169,252,0.45); }}
.adv-strong  {{ background: rgba(255,209,102,0.22); color: #b88200;             border-color: rgba(255,209,102,0.55); }}

/* Mini stats line beneath Chart 1 */
.mini-stats   {{ color: var(--text-slate); font-size: 0.95rem; margin: 6px 0 8px 0; }}
.mini-stats b {{ color: var(--text-dark); }}

/* --- Why this solution works (light panel) --- */
.why-panel {{
  background: var(--card-bg);
  border: 1px solid var(--card-bd);
  border-left: 5px solid var(--primary);
  border-radius: 16px;
  padding: 20px 24px;
  box-shadow: var(--card-sh);
  margin-bottom: 1.2rem;
}}
.why-title {{ color: var(--text-dark); font-size: 1.15rem; font-weight: 800; margin: 0 0 10px 0; }}
.why-list  {{ list-style: none; padding: 0; margin: 0; }}
.why-list li {{ position: relative; padding: 8px 0 8px 30px; color: var(--text-dark); font-size: 0.98rem; line-height: 1.55; border-bottom: 1px solid rgba(20,40,71,0.06); }}
.why-list li:last-child {{ border-bottom: 0; }}
.why-list li::before {{
  content: "✓"; position: absolute; left: 0; top: 8px;
  width: 22px; height: 22px; border-radius: 999px;
  background: rgba(6,214,160,0.18); color: #028b69;
  font-weight: 800; font-size: 0.85rem;
  display: flex; align-items: center; justify-content: center;
}}

/* --- Why No ML card --- */
.no-ml-card {{
  background: var(--card-bg);
  border: 1px solid var(--card-bd);
  border-left: 5px solid var(--accent);
  border-radius: 16px;
  padding: 18px 22px;
  box-shadow: var(--card-sh);
  margin-bottom: 1.2rem;
}}
.no-ml-title {{ color: var(--text-dark); font-size: 1.10rem; font-weight: 800; margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px; }}
.no-ml-title::before {{ content: "🚫"; font-size: 1.1rem; }}
.no-ml-body  {{ color: var(--text-dark); font-size: 0.97rem; line-height: 1.55; margin: 0; }}
.no-ml-body b, .no-ml-body strong {{ color: #b88200; }}

/* --- Player narrative (batter/bowler short story under each rank table) ---
   Renders on the dark navy page background (Streamlit does not actually nest
   it inside .section-card), so the text must use light navy-side tokens. */
.player-narrative {{
  margin: 10px 0 0 0;
  color: var(--navy-body) !important;
  font-size: 0.94rem;
  line-height: 1.55;
}}
.player-narrative b, .player-narrative strong {{ color: var(--accent) !important; }}

/* --- Bowler-credit note (replaces inline styling in app.py) ---
   Same situation: appears on the dark navy page, so use light text. */
.bowler-credit-note {{
  background: rgba(255,107,157,0.12);
  border-left: 3px solid var(--bowler);
  color: var(--navy-body) !important;
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 0.92rem;
  line-height: 1.5;
  margin: 8px 0 0 0;
}}
.bowler-credit-note b, .bowler-credit-note strong {{ color: var(--accent) !important; }}
.bowler-credit-note code {{
  background: rgba(255,255,255,0.10);
  color: var(--navy-ink) !important;
  padding: 1px 6px; border-radius: 4px; font-size: 0.92em;
}}

/* --- Streamlit dataframe inside light cards --- */
.section-card .stDataFrame, .section-card .stDataFrame * {{ color: var(--text-dark) !important; }}
.section-card .stDataFrame [data-testid="StyledDataFrameDataCell"],
.section-card .stDataFrame [data-testid="dataframe-cell"] {{ background: var(--soft-cell) !important; }}

/* --- Download buttons (kept blue gradient) --- */
.stDownloadButton button {{
  background: linear-gradient(135deg, var(--primary) 0%, #2d8bd6 100%) !important;
  color: white !important; border: none !important; border-radius: 10px !important;
  font-weight: 700 !important; padding: 10px 16px !important;
  box-shadow: 0 6px 18px rgba(61,169,252,0.25) !important;
}}
.stDownloadButton button:hover {{ transform: translateY(-1px); }}

/* --- Expanders (light to match cards) --- */
div[data-testid="stExpander"] {{
  background: var(--card-bg) !important;
  border: 1px solid var(--card-bd) !important;
  border-radius: 14px !important;
  margin-bottom: 0.6rem;
  box-shadow: var(--card-sh);
}}
div[data-testid="stExpander"] summary {{ color: var(--text-dark) !important; font-weight: 700 !important; padding: 12px 16px !important; }}
div[data-testid="stExpander"] [data-testid="stMarkdownContainer"] *,
div[data-testid="stExpander"] code, div[data-testid="stExpander"] pre {{ color: var(--text-dark) !important; }}
div[data-testid="stExpander"] pre {{ background: var(--soft-cell) !important; border: 1px solid var(--card-bd); }}

/* --- LIGHT-CARD TEXT OVERRIDE ---
   Force dark text inside every light surface. !important wins against any
   default Streamlit colour rule. */
.exec-card, .exec-card *,
.kpi-card, .kpi-card *,
.section-card, .section-card *,
.rmt-cell, .rmt-cell *,
.story-cell, .story-cell *,
.rank-table, .rank-table *,
.why-panel, .why-panel *,
.no-ml-card, .no-ml-card *,
.insight-callout, .insight-callout *,
.mini-stats, .mini-stats * {{ color: var(--text-dark) !important; }}

/* Captions and small text INSIDE light cards — slate (visible on white) */
.section-card .stCaption, .section-card [data-testid="stCaption"],
.section-card .stCaption *, .section-card [data-testid="stCaption"] *,
.section-card small,
.exec-card .stCaption, .exec-card [data-testid="stCaption"],
.why-panel .stCaption, .why-panel [data-testid="stCaption"],
.no-ml-card .stCaption, .no-ml-card [data-testid="stCaption"],
div[data-testid="stExpander"] .stCaption,
div[data-testid="stExpander"] [data-testid="stCaption"] {{ color: var(--text-slate) !important; }}

/* Headings inside light cards */
.exec-card h1, .exec-card h2, .exec-card h3, .exec-card h4, .exec-card h5, .exec-card h6,
.kpi-card h1, .kpi-card h2, .kpi-card h3, .kpi-card h4, .kpi-card h5, .kpi-card h6,
.section-card h1, .section-card h2, .section-card h3, .section-card h4, .section-card h5, .section-card h6,
.rmt-cell h1, .rmt-cell h2, .rmt-cell h3, .rmt-cell h4, .rmt-cell h5, .rmt-cell h6,
.story-cell h1, .story-cell h2, .story-cell h3, .story-cell h4, .story-cell h6,
.why-panel h1, .why-panel h2, .why-panel h3, .why-panel h4, .why-panel h5, .why-panel h6,
.no-ml-card h1, .no-ml-card h2, .no-ml-card h3, .no-ml-card h4, .no-ml-card h5, .no-ml-card h6,
div[data-testid="stExpander"] h1, div[data-testid="stExpander"] h2, div[data-testid="stExpander"] h3,
div[data-testid="stExpander"] h4, div[data-testid="stExpander"] h5, div[data-testid="stExpander"] h6 {{ color: var(--text-dark) !important; }}

/* Streamlit dataframe inside light cards — force dark text on every cell variant */
.section-card .stDataFrame,
.section-card .stDataFrame *,
.section-card [data-testid="stDataFrame"],
.section-card [data-testid="stDataFrame"] *,
.section-card [data-testid="StyledDataFrameDataCell"],
.section-card [data-testid="dataframe-cell"],
.section-card [data-testid="stDataFrameResizable"] *,
.section-card .stDataFrame [class*="cell"],
.section-card .stDataFrame [class*="header"],
.section-card .stDataFrame th,
.section-card .stDataFrame td {{ color: var(--text-dark) !important; }}
.section-card [data-testid="StyledDataFrameDataCell"],
.section-card [data-testid="dataframe-cell"] {{ background: var(--soft-cell) !important; }}

/* Bold / strong / em / code / a inside light cards stay dark, accent on anchors */
.exec-card b, .exec-card strong,
.kpi-card b, .kpi-card strong,
.section-card b, .section-card strong,
.rmt-cell b, .rmt-cell strong,
.story-cell b, .story-cell strong,
.why-panel b, .why-panel strong,
.no-ml-card b, .no-ml-card strong,
.insight-callout b, .insight-callout strong {{ color: var(--text-dark) !important; }}

.section-card code, .why-panel code,
div[data-testid="stExpander"] code {{
  background: rgba(20,40,71,0.08); color: var(--text-dark) !important;
  padding: 1px 6px; border-radius: 4px; font-size: 0.92em;
}}

/* Re-apply accent colours. These selectors must be MORE specific than
   `.kpi-card *` (0,0,1,1), so each is parent-scoped. */
.section-card .rmt-cell .rmt-label                {{ color: var(--primary) !important; }}
.section-card .story-cell h5                      {{ color: #028b69 !important; }}
.section-card .rank-table tr.rank-1 td:first-child,
.section-card .rank-table tr.rank-1 .rank-pill,
.rank-table tr.rank-1 td:first-child,
.rank-table tr.rank-1 .rank-pill                  {{ color: #b88200 !important; }}
.section-card .rank-table .rank-pill,
.rank-table .rank-pill                            {{ color: var(--text-slate) !important; }}
.exec-card .exec-label                            {{ color: var(--text-slate) !important; }}
.exec-card .exec-sublabel                         {{ color: var(--text-slate) !important; }}
.exec-card .exec-value                            {{ color: var(--text-dark) !important; }}
.exec-card .exec-icon                             {{ color: var(--text-dark) !important; }}
.kpi-card .kpi-label                              {{ color: var(--text-slate) !important; }}
.kpi-card .kpi-value                              {{ color: var(--text-dark) !important; }}
.kpi-card .kpi-hint                               {{ color: var(--text-mute) !important; }}
.kpi-card .kpi-icon                               {{ color: var(--text-dark) !important; }}
.section-card .mini-stats                         {{ color: var(--text-slate) !important; }}
.insight-callout b, .insight-callout strong       {{ color: #b88200 !important; }}
.no-ml-card .no-ml-body b,
.no-ml-card .no-ml-body strong                    {{ color: #b88200 !important; }}
.section-card .section-sub                        {{ color: var(--text-slate) !important; }}
.section-card .section-title                      {{ color: var(--text-dark) !important; }}
.why-panel .why-title                             {{ color: var(--text-dark) !important; }}
.no-ml-card .no-ml-title                          {{ color: var(--text-dark) !important; }}
.section-card .badge,
.section-card .badge.badge                        {{ color: var(--primary) !important; }}
.section-card .badge-amber                        {{ color: #b88200 !important; }}
.section-card .badge-green                        {{ color: #028b69 !important; }}
.section-card .badge-soft                         {{ color: var(--text-slate) !important; }}
.section-card .adv-small                          {{ color: var(--text-slate) !important; }}
.section-card .adv-mod                            {{ color: var(--primary) !important; }}
.section-card .adv-strong                         {{ color: #b88200 !important; }}
.section-card .player-narrative                   {{ color: var(--text-slate) !important; }}
.section-card .player-narrative b                 {{ color: var(--text-dark) !important; }}

/* Surprise hero stays dark with light text — keep navy ink */
.surprise-hero, .surprise-hero *                  {{ color: var(--ink) !important; }}
.surprise-hero .surprise-headline                 {{ color: var(--ink) !important; }}
.surprise-hero .surprise-cell h4                  {{ color: var(--accent) !important; }}
.surprise-hero .surprise-cell p                   {{ color: var(--navy-body) !important; }}
.surprise-hero b, .surprise-hero strong           {{ color: var(--accent) !important; }}

/* --- Judge-mode adjustments --- */
.judge .hero-title          {{ font-size: 2.55rem; }}
.judge .exec-value          {{ font-size: 1.95rem; }}
.judge .kpi-value           {{ font-size: 1.68rem; }}
.judge .section-title       {{ font-size: 1.50rem; }}
.judge .rmt-cell            {{ font-size: 1.05rem; }}
.judge .story-cell          {{ font-size: 1.05rem; }}
.judge .insight-callout     {{ font-size: 1.20rem; }}
.judge .surprise-headline   {{ font-size: 1.55rem; }}
.judge .why-list li         {{ font-size: 1.08rem; }}

footer, [data-testid="stStatusWidget"] {{ visibility: hidden; }}
</style>
"""


# --- Plotly templates ------------------------------------------------------------
def dark_plotly_template() -> go.layout.Template:
    """Dark-stadium template — preserved for backward compatibility."""
    WHITE = "#ffffff"
    SOFT_WHITE = "#e6ecf5"
    return go.layout.Template(
        layout=go.Layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=15, color=WHITE),
            xaxis=dict(
                gridcolor="rgba(255,255,255,0.08)", linecolor="rgba(255,255,255,0.18)",
                zeroline=False, tickfont=dict(color=WHITE, size=15),
                title_font=dict(color=SOFT_WHITE, size=14), color=WHITE,
            ),
            yaxis=dict(
                gridcolor="rgba(255,255,255,0.08)", linecolor="rgba(255,255,255,0.18)",
                zeroline=False, tickfont=dict(color=WHITE, size=15),
                title_font=dict(color=SOFT_WHITE, size=14), color=WHITE,
            ),
            colorway=[COLORS["primary"], COLORS["winning"], COLORS["losing"],
                      COLORS["accent"], COLORS["bowler"]],
            hoverlabel=dict(bgcolor="rgba(10,22,40,0.95)",
                            bordercolor=COLORS["primary"],
                            font=dict(color=WHITE, size=14)),
            margin=dict(l=40, r=40, t=50, b=50),
        )
    )


def light_plotly_template() -> go.layout.Template:
    """Light Sports Analytics template — explicit white chart background, dark navy text.

    Background is solid white (not transparent) so charts stay readable even
    if they ever render outside a `.section-card` wrapper.
    """
    DARK = "#142847"
    SLATE = COLORS["text_slate"]
    WHITE = "#FFFFFF"
    return go.layout.Template(
        layout=go.Layout(
            paper_bgcolor=WHITE,
            plot_bgcolor=WHITE,
            font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=18, color=DARK),
            xaxis=dict(
                gridcolor="rgba(20,40,71,0.08)", linecolor="rgba(20,40,71,0.25)",
                zeroline=False, tickfont=dict(color=DARK, size=16),
                title_font=dict(color=DARK, size=18, family="Inter, sans-serif"),
                color=DARK,
            ),
            yaxis=dict(
                gridcolor="rgba(20,40,71,0.08)", linecolor="rgba(20,40,71,0.25)",
                zeroline=False, tickfont=dict(color=DARK, size=16),
                title_font=dict(color=DARK, size=18, family="Inter, sans-serif"),
                color=DARK,
            ),
            colorway=[COLORS["primary"], COLORS["winning"], COLORS["losing"],
                      COLORS["accent"], COLORS["bowler"]],
            hoverlabel=dict(bgcolor=WHITE,
                            bordercolor=COLORS["primary"],
                            font=dict(color=DARK, size=15, family="Inter, sans-serif")),
            margin=dict(l=50, r=40, t=60, b=60),
        )
    )


def register_template(name: str = "ipl_dark") -> str:
    """Register a Plotly template by name. Backward-compatible:
    - register_template() or register_template("ipl_dark") → registers the dark template (legacy).
    - register_template("ipl_light")                       → registers the new light template.
    Returns the name so callers can pass it straight into `template=`.
    """
    if name == "ipl_light":
        pio.templates[name] = light_plotly_template()
    else:
        pio.templates[name] = dark_plotly_template()
    return name
