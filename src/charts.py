"""Plotly figures with premium Sports-Analytics-Studio styling.

Function signatures and the underlying data are unchanged — this module only
restyles. Calculation logic lives in `analysis.py`.

Theme: hybrid Sports Analytics Studio.
- Chart surfaces sit on white .section-card backgrounds, so axes/text use a
  dark-navy ink for high judge readability.
- Bar colours preserved from the original palette (electric blue, green,
  coral, amber, pink) so the visual identity stays consistent with the rest
  of the page.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from .analysis import PhaseStats, TossStats, PHASE_ORDER
from .theme import COLORS, register_template

# Register both templates (light is used for charts; dark is preserved so any
# caller that imports register_template("ipl_dark") still works).
register_template("ipl_dark")
_TEMPLATE = register_template("ipl_light")

# Text / axis colours on the light card surface
INK_DARK   = "#142847"
INK_SLATE  = "#142847"
BAR_BORDER = "rgba(20, 40, 71, 0.20)"

# Bar palette (unchanged)
ACCENT_TOSS_WON   = COLORS["primary"]
ACCENT_TOSS_LOST  = "#A8C0DD"   # lighter blue so it pairs cleanly with primary on a white surface
ACCENT_WIN        = COLORS["winning"]
ACCENT_LOSE       = COLORS["losing"]
ACCENT_DECISIVE   = COLORS["accent"]
ACCENT_BATTERS    = COLORS["primary"]
ACCENT_BOWLERS    = COLORS["bowler"]
ACCENT_TOP1       = COLORS["accent"]


def _base_layout(title: str | None = None, height: int = 380) -> dict:
    return dict(
        title=(
            dict(text=title, x=0.02, xanchor="left",
                 font=dict(size=20, color=INK_DARK))
            if title else None
        ),
        template=_TEMPLATE,
        margin=dict(l=50, r=40, t=60 if title else 30, b=50),
        height=height,
        showlegend=False,
    )


def chart_toss(toss: TossStats) -> go.Figure:
    labels = ["Toss winner", "Toss loser"]
    values = [toss.toss_pct, toss.loss_pct]
    colors = [ACCENT_TOSS_WON, ACCENT_TOSS_LOST]

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker=dict(
                color=colors,
                line=dict(color=BAR_BORDER, width=1),
            ),
            text=[f"<b>{v}%</b>" for v in values],
            textposition="outside",
            textfont=dict(size=22, color=INK_DARK),
            hovertemplate="<b>%{x}</b><br>Match win rate: %{y}%<extra></extra>",
            width=[0.55, 0.55],
        )
    )
    # 50% coin-flip reference line
    fig.add_hline(
        y=50,
        line_dash="dot",
        line_width=2.5,
        line_color="#B88200",
        annotation_text="Coin flip · 50%",
        annotation_position="top right",
        annotation_font_size=14,
        annotation_font_color="#B88200",
    )
    # Delta annotation above the toss-winner bar (e.g. "+0.4 pp vs coin flip")
    fig.add_annotation(
        x="Toss winner",
        y=toss.toss_pct + 8,
        text=f"<b>{toss.delta_from_coin_flip:+.1f} pp</b> vs coin flip",
        showarrow=False,
        font=dict(size=14, color="#B88200"),
        bgcolor="#FFF7E0",
        bordercolor="#E0A82E",
        borderwidth=1,
        borderpad=5,
    )
    fig.update_layout(**_base_layout(height=400))
    fig.update_yaxes(
        title_text="Match win rate (%)",
        range=[0, max(values) + 22],
        title_font=dict(size=18, color=INK_DARK),
    )
    fig.update_xaxes(title_text=None, tickfont=dict(size=18, color=INK_DARK))
    return fig


def chart_phase(phase: PhaseStats) -> go.Figure:
    avg = phase.avg
    fig = go.Figure()
    fig.add_bar(
        x=PHASE_ORDER,
        y=avg["Winning team"].tolist(),
        name="Winning team",
        marker=dict(color=ACCENT_WIN, line=dict(color=BAR_BORDER, width=1)),
        text=[f"<b>{v}</b>" for v in avg["Winning team"]],
        textposition="outside",
        textfont=dict(size=18, color=INK_DARK),
        hovertemplate="<b>%{x} — Winning team</b><br>Avg runs: %{y}<extra></extra>",
    )
    fig.add_bar(
        x=PHASE_ORDER,
        y=avg["Losing team"].tolist(),
        name="Losing team",
        marker=dict(color=ACCENT_LOSE, line=dict(color=BAR_BORDER, width=1)),
        text=[f"<b>{v}</b>" for v in avg["Losing team"]],
        textposition="outside",
        textfont=dict(size=18, color=INK_DARK),
        hovertemplate="<b>%{x} — Losing team</b><br>Avg runs: %{y}<extra></extra>",
    )
    layout = _base_layout(height=460)
    layout["showlegend"] = True
    layout["legend"] = dict(
        orientation="h", yanchor="bottom", y=1.04, x=0,
        font=dict(color=INK_DARK, size=18, family="Inter, sans-serif"),
        bgcolor="rgba(255,255,255,0)",
        bordercolor="rgba(20,40,71,0)",
    )
    layout["barmode"] = "group"
    layout["margin"] = dict(l=55, r=40, t=100, b=55)   # extra top room for gap labels
    fig.update_layout(**layout)
    fig.update_yaxes(
        title_text="Average runs per innings",
        range=[0, float(avg.values.max()) * 1.28],
        title_font=dict(size=18, color=INK_DARK),
    )
    fig.update_xaxes(title_text=None, tickfont=dict(size=18, color=INK_DARK))

    # Gap label above each phase pair (compact pill, amber for decisive)
    for p in PHASE_ORDER:
        top_y = float(max(avg.loc[p, "Winning team"], avg.loc[p, "Losing team"]))
        is_decisive = (p == phase.decisive_phase)
        fig.add_annotation(
            x=p,
            y=top_y + (top_y * 0.14),
            text=f"<b>+{phase.gap[p]} runs</b>",
            showarrow=False,
            font=dict(size=18 if is_decisive else 16,
                      color="#B88200" if is_decisive else INK_DARK),
            bgcolor="#FFF7E0" if is_decisive else "#F0F4FB",
            bordercolor="#E0A82E" if is_decisive else "rgba(20,40,71,0.20)",
            borderwidth=1.5 if is_decisive else 1,
            borderpad=5,
        )

    # Strengthened decisive-phase callout
    fig.add_annotation(
        x=phase.decisive_phase,
        xshift=-28,
        y=float(avg.loc[phase.decisive_phase, "Winning team"]),
        text=f"<b>Most decisive phase</b><br>+{phase.decisive_gap} runs (W − L)",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.3,
        arrowwidth=2,
        arrowcolor="#E0A82E",
        ax=50,
        ay=-78,
        bgcolor="#FFF7E0",
        bordercolor="#E0A82E",
        borderwidth=2,
        borderpad=8,
        font=dict(size=16, color="#B88200", family="Inter, sans-serif"),
    )
    return fig


def chart_phase_gap(phase: PhaseStats) -> go.Figure:
    gaps = [float(phase.gap[p]) for p in PHASE_ORDER]
    colors = [
        ACCENT_DECISIVE if p == phase.decisive_phase else "rgba(61, 169, 252, 0.65)"
        for p in PHASE_ORDER
    ]
    fig = go.Figure(
        go.Bar(
            x=PHASE_ORDER,
            y=gaps,
            marker=dict(
                color=colors,
                line=dict(color="rgba(255,255,255,0.55)", width=1.5),
            ),
            text=[f"<b>+{g} runs</b>" for g in gaps],
            textposition="outside",
            textfont=dict(size=18, color="#E8EEF8"),
            hovertemplate="<b>%{x}</b><br>Winning − Losing: +%{y} runs<extra></extra>",
            width=[0.55] * 3,
        )
    )
    layout = _base_layout(height=340)
    layout["paper_bgcolor"] = "rgba(0,0,0,0)"
    layout["plot_bgcolor"] = "rgba(0,0,0,0)"
    fig.update_layout(**layout)
    fig.update_yaxes(
        title_text="Run gap (winning − losing)",
        range=[0, max(gaps) * 1.45 if max(gaps) > 0 else 1],
        title_font=dict(size=18, color="#E8EEF8"),
        tickfont=dict(color="#B8C4D9"),
        gridcolor="rgba(255,255,255,0.08)",
        zerolinecolor="rgba(255,255,255,0.18)",
    )
    fig.update_xaxes(
        title_text=None,
        tickfont=dict(size=18, color="#E8EEF8"),
        linecolor="rgba(255,255,255,0.18)",
    )
    return fig


def _top1_color_list(n: int, base_color: str) -> list[str]:
    """Highlight top-1 (the last row after `iloc[::-1]`) with accent amber."""
    colors = [base_color] * n
    if n > 0:
        colors[-1] = ACCENT_TOP1
    return colors


def chart_top_batters(batters: pd.DataFrame) -> go.Figure:
    df = batters.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=df["Runs"],
            y=df["Batter"],
            orientation="h",
            marker=dict(
                color=_top1_color_list(len(df), ACCENT_BATTERS),
                line=dict(color=BAR_BORDER, width=1),
            ),
            text=[f"<b>{v:,}</b>" for v in df["Runs"]],
            textposition="outside",
            textfont=dict(size=18, color=INK_DARK),
            hovertemplate="<b>%{y}</b><br>Runs: %{x:,}<extra></extra>",
        )
    )
    layout = _base_layout(height=400)
    layout["margin"] = dict(l=160, r=60, t=30, b=55)   # extra left room for long player names
    fig.update_layout(**layout)
    fig.update_xaxes(
        title_text="Runs",
        range=[0, df["Runs"].max() * 1.22],
        title_font=dict(size=18, color=INK_DARK),
    )
    fig.update_yaxes(title_text=None, automargin=True, tickfont=dict(size=18, color=INK_DARK))
    return fig


def chart_top_bowlers(bowlers: pd.DataFrame) -> go.Figure:
    df = bowlers.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=df["Wickets"],
            y=df["Bowler"],
            orientation="h",
            marker=dict(
                color=_top1_color_list(len(df), ACCENT_BOWLERS),
                line=dict(color=BAR_BORDER, width=1),
            ),
            text=[f"<b>{v}</b>" for v in df["Wickets"]],
            textposition="outside",
            textfont=dict(size=18, color=INK_DARK),
            hovertemplate="<b>%{y}</b><br>Wickets: %{x}<extra></extra>",
        )
    )
    layout = _base_layout(height=400)
    layout["margin"] = dict(l=160, r=60, t=30, b=55)   # extra left room for long player names
    fig.update_layout(**layout)
    fig.update_xaxes(
        title_text="Wickets (bowler-credited only)",
        range=[0, df["Wickets"].max() * 1.22],
        title_font=dict(size=18, color=INK_DARK),
    )
    fig.update_yaxes(title_text=None, automargin=True, tickfont=dict(size=18, color=INK_DARK))
    return fig
