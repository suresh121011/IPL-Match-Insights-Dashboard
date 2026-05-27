"""IPL Crunch 26 — Streamlit dashboard (premium dark stadium build).

Run:  python -m streamlit run app.py
"""
from __future__ import annotations

import streamlit as st

from src.data_loader import load_matches_cached
from src.data_cleaning import prepare, SELECTED_SEASONS
from src.analysis import (
    toss_stats,
    phase_stats,
    attach_ratio,
    top_batters,
    top_bowlers,
    methodology_stats,
    BOWLER_WICKETS,
)
from src.charts import (
    chart_toss,
    chart_phase,
    chart_phase_gap,
    chart_top_batters,
    chart_top_bowlers,
)
from src.insights import (
    surprising_insight,
    build_insights_markdown,
    build_summary_csv,
    write_outputs_to_disk,
)
from src import theme
from src import ui_components as ui
from src import storytelling as story

# --- Page config -----------------------------------------------------------------
st.set_page_config(
    page_title="IPL Crunch 26 — What Really Wins IPL Matches?",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(theme.CSS, unsafe_allow_html=True)


# --- Sidebar controls ------------------------------------------------------------
DEFAULT_ANALYSIS_MODE = "Full 5 seasons (2021–2025)"
SEASON_WISE_MODE = "Season-wise"
DEFAULT_SEASON = SELECTED_SEASONS[-1]  # "2025"
DEFAULT_JUDGE_MODE = False


def init_session_state() -> None:
    """Set default values BEFORE any widget with these keys is instantiated."""
    st.session_state.setdefault("analysis_mode", DEFAULT_ANALYSIS_MODE)
    st.session_state.setdefault("selected_season", DEFAULT_SEASON)
    st.session_state.setdefault("judge_mode", DEFAULT_JUDGE_MODE)


def reset_filters() -> None:
    """Streamlit callback — runs before the next render pass, safe to mutate widget keys."""
    st.session_state["analysis_mode"] = DEFAULT_ANALYSIS_MODE
    st.session_state["selected_season"] = DEFAULT_SEASON
    st.session_state["judge_mode"] = DEFAULT_JUDGE_MODE


init_session_state()

st.sidebar.markdown("### 🎛️ IPL Crunch 26 controls")

analysis_mode = st.sidebar.radio(
    "Analysis mode",
    [DEFAULT_ANALYSIS_MODE, SEASON_WISE_MODE],
    key="analysis_mode",
)
chosen_season = None
if analysis_mode == SEASON_WISE_MODE:
    chosen_season = st.sidebar.selectbox(
        "Season",
        SELECTED_SEASONS,
        key="selected_season",
    )

st.sidebar.markdown("---")
judge_mode = st.sidebar.toggle(
    "🎯 Judge mode",
    key="judge_mode",
    help="Streamlined layout with larger fonts — built for the < 2-minute scan.",
)
st.sidebar.button("↻ Reset filters", on_click=reset_filters, use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.caption("IPL 2026 is excluded from the dataset — partial season.")


# --- Determine scope -------------------------------------------------------------
if analysis_mode == SEASON_WISE_MODE and chosen_season:
    seasons = (chosen_season,)
    scope_label = f"Current scope: IPL {chosen_season}"
    scope_seasons_text = f"IPL {chosen_season}"
else:
    seasons = tuple(SELECTED_SEASONS)
    scope_label = "Current scope: IPL 2021–2025"
    scope_seasons_text = "IPL 2021–2025"


# --- Cached compute --------------------------------------------------------------
@st.cache_data(show_spinner="Crunching ball-by-ball data…")
def compute_all(seasons_tuple: tuple):
    df_raw = load_matches_cached()
    df = prepare(df_raw, list(seasons_tuple))
    toss = toss_stats(df)
    phase = phase_stats(df)
    phase = attach_ratio(phase, toss)
    tb = top_batters(df)
    tw = top_bowlers(df)
    method = methodology_stats(df_raw, df, list(seasons_tuple))
    return df_raw, df, toss, phase, tb, tw, method


df_raw, df, toss, phase, tb, tw, method = compute_all(seasons)

# Extra KPI metrics derived from prepared df (no calculation changes elsewhere)
balls_analyzed = int(len(df))
total_runs     = int(df["runs_total"].sum())
total_wickets  = int(method["bowler_credited_wickets"])
n_seasons      = len(seasons)


# --- Judge-mode wrapper open -----------------------------------------------------
if judge_mode:
    st.markdown('<div class="judge">', unsafe_allow_html=True)


# --- Hero ------------------------------------------------------------------------
st.markdown(
    ui.hero(
        title="🏏 IPL Crunch 26 — What Really Wins IPL Matches?",
        subtitle="Toss luck, phase dominance, and player impact — tested with ball-by-ball IPL data.",
        scope_label=scope_seasons_text,
    ),
    unsafe_allow_html=True,
)
st.caption("IPL 2026 is excluded — partial season. All figures span the latest five completed seasons (2021–2025).")


# --- Executive Summary (3 large cards) ------------------------------------------
exec_cards = story.executive_summary_content(toss, phase, tb, tw)
st.markdown(
    ui.executive_summary(exec_cards["toss"], exec_cards["phase"], exec_cards["players"]),
    unsafe_allow_html=True,
)


# --- KPI row (7 cards) -----------------------------------------------------------
season_kpi_value = str(n_seasons) if n_seasons > 1 else chosen_season
season_kpi_hint  = "Latest 5 completed" if n_seasons > 1 else "Single season"

st.markdown(
    ui.kpi_grid([
        ui.kpi_card("📅", "Seasons analyzed",   season_kpi_value, season_kpi_hint),
        ui.kpi_card("🏟️", "Matches analyzed",   f"{toss.n_matches:,}", scope_seasons_text),
        ui.kpi_card("🎯", "Balls analyzed",     f"{balls_analyzed:,}", "Overs 0–19 only"),
        ui.kpi_card("🏏", "Total runs",         f"{total_runs:,}", "Across all innings in scope"),
        ui.kpi_card("🎳", "Total wickets",      f"{total_wickets:,}", "Bowler-credited only"),
        ui.kpi_card("🪙", "Toss winner win-rate", f"{toss.toss_pct}%", f"{toss.delta_from_coin_flip:+.1f} pp vs coin flip"),
        ui.kpi_card("⚡", "Most decisive phase", phase.decisive_phase, f"+{phase.decisive_gap} runs (W − L)"),
    ]),
    unsafe_allow_html=True,
)


# --- Surprising-finding one-liner (top callout) ----------------------------------
st.markdown(ui.insight_callout(surprising_insight(toss, phase)), unsafe_allow_html=True)


# --- Chart 1: Toss impact --------------------------------------------------------
c1 = story.chart1_explanation(toss)

title_html_1 = f"Chart 1 · Toss impact {ui.badge('Q1')} {ui.advantage_badge(c1['advantage'])}"
st.markdown(
    ui.section_open(
        title_html_1,
        f"Match-win rate for toss winners vs toss losers across {toss.n_matches} matches.",
    ),
    unsafe_allow_html=True,
)
st.plotly_chart(chart_toss(toss), use_container_width=True, config={"displayModeBar": False})
st.markdown(ui.mini_stats_line(c1["mini_stats"]), unsafe_allow_html=True)
st.markdown(ui.rmt_block(c1["result"], c1["meaning"], c1["takeaway"]), unsafe_allow_html=True)
st.markdown(ui.section_close(), unsafe_allow_html=True)


# --- Chart 2: Phase impact -------------------------------------------------------
c2 = story.chart2_explanation(phase)

title_html_2 = f"Chart 2 · Phase impact {ui.badge('Q2')} {ui.badge('Decisive: ' + phase.decisive_phase, 'amber')}"
st.markdown(
    ui.section_open(
        title_html_2,
        "Average runs per innings in each phase, split by winning vs losing team.",
    ),
    unsafe_allow_html=True,
)
st.plotly_chart(chart_phase(phase), use_container_width=True, config={"displayModeBar": False})
st.markdown(ui.rmt_block(c2["result"], c2["meaning"], c2["takeaway"]), unsafe_allow_html=True)
st.markdown(ui.story_trio(c2["happened"], c2["matters"], c2["surprised"]), unsafe_allow_html=True)

if not judge_mode:
    st.markdown("##### Phase-gap (Winning − Losing) per phase")
    gap_col, count_col = st.columns([1.4, 1])
    with gap_col:
        st.plotly_chart(chart_phase_gap(phase), use_container_width=True, config={"displayModeBar": False})
    with count_col:
        st.caption("Innings count per phase (how many innings reached each phase)")
        st.dataframe(phase.counts, use_container_width=True)
        st.caption(
            "Chasing teams that finish before the death overs are correctly excluded from "
            "death-overs averages, so figures reflect real phase contribution — not extrapolated 20-over totals."
        )
st.markdown(ui.section_close(), unsafe_allow_html=True)


# --- Top performers --------------------------------------------------------------
p = story.players_explanation(tb, tw)

st.markdown(
    ui.section_open(
        f"Top performers {ui.badge('Q3')}",
        f"Top 5 batters by runs and top 5 bowlers by wickets — {scope_seasons_text}.",
    ),
    unsafe_allow_html=True,
)
b_col, w_col = st.columns(2)
with b_col:
    st.markdown("**🏏 Top 5 Batters (runs)**")
    st.plotly_chart(chart_top_batters(tb), use_container_width=True, config={"displayModeBar": False})
    st.markdown(ui.rank_table(tb, "Batter", "Runs", value_fmt="{:,}"), unsafe_allow_html=True)
    st.markdown(f"<p class='player-narrative'>{p['batter_line']}</p>", unsafe_allow_html=True)
with w_col:
    st.markdown("**🎳 Top 5 Bowlers (wickets)**")
    st.plotly_chart(chart_top_bowlers(tw), use_container_width=True, config={"displayModeBar": False})
    st.markdown(ui.rank_table(tw, "Bowler", "Wickets", value_fmt="{}"), unsafe_allow_html=True)
    st.markdown(f"<p class='player-narrative'>{p['bowler_line']}</p>", unsafe_allow_html=True)

st.markdown(
    '<p class="bowler-credit-note">'
    "Wickets are credited to the bowler only when <code>wicket_kind</code> is one of: "
    "bowled, caught, caught and bowled, lbw, stumped, hit wicket. "
    "<b>Run-outs are excluded</b> so the bowling leaderboard reflects bowler skill, not fielding luck."
    "</p>",
    unsafe_allow_html=True,
)
st.markdown(ui.section_close(), unsafe_allow_html=True)


# --- Why this solution works (always visible, including judge mode) -------------
st.markdown(
    ui.why_panel("Why this solution works", story.why_solution_works(toss, phase)),
    unsafe_allow_html=True,
)


# --- Surprising-finding hero card -----------------------------------------------
sf = story.surprising_insight_full(toss, phase)
st.markdown(
    ui.surprise_hero(sf["headline"], sf["why"], sf["strategy"], sf["evidence"]),
    unsafe_allow_html=True,
)


# --- Why No ML? (hidden in judge mode) ------------------------------------------
if not judge_mode:
    ml_title, ml_body = story.no_ml_explainer()
    st.markdown(ui.no_ml_card(ml_title, ml_body), unsafe_allow_html=True)


# --- Downloads ------------------------------------------------------------------
md_text = build_insights_markdown(toss, phase, tb, tw, method)
csv_text = build_summary_csv(toss, phase, tb, tw)
try:
    write_outputs_to_disk(md_text, csv_text, md_path="insights.md", csv_path="data/processed/summary.csv")
except Exception:
    pass

if not judge_mode:
    d1, d2, _ = st.columns([1, 1, 3])
    with d1:
        st.download_button(
            "⬇️ Download insights.md",
            data=md_text,
            file_name="insights.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "⬇️ Download summary.csv",
            data=csv_text,
            file_name="summary.csv",
            mime="text/csv",
            use_container_width=True,
        )


# --- Expanders (default view only; judge mode shows just one link line) ----------
if judge_mode:
    st.caption("💡 Toggle Judge mode off in the sidebar to see Methodology, Data cleaning, and Dataset health expanders.")
else:
    with st.expander("🧭 How this answers the problem statement"):
        for line in story.how_this_answers(toss, phase, tb, tw, scope_seasons_text):
            st.markdown(f"- {line}", unsafe_allow_html=True)

    with st.expander("📐 Methodology & formulas"):
        md_items = [
            ("Dataset rows", f"{method['dataset_rows']:,}"),
            ("Seasons selected", method["seasons_selected"]),
            ("Matches included", method["matches_included"]),
            ("Matches excluded (outside selected seasons)", method["matches_excluded"]),
            ("Over filter used", method["over_filter"]),
            ("Phase boundaries", method["phase_boundaries"]),
            ("Bowler-credit wicket rules", method["bowler_credit_rules"]),
            ("No-result match handling", method["no_result_handling"]),
            (
                "Cross-check — bowler-credited wickets",
                f"{method['bowler_credited_wickets']:,} of {method['all_dismissals']:,} dismissals "
                f"({method['bowler_credit_ratio_pct']}%)",
            ),
        ]
        for k, v in md_items:
            st.markdown(f"- **{k}:** {v}")

        st.markdown("**Formulas used**")
        st.code(
            """\
toss_pct  = (df_matches['toss_winner'] == df_matches['winner']).mean() * 100

inn_phase = df.groupby(['match_id','batting_team','phase'])['runs_total'].sum()
phase_avg = inn_phase.groupby(['phase','team_outcome']).mean()
decisive  = (winning_avg - losing_avg).idxmax()

top_batters = df.groupby('batter')['runs_batter'].sum().nlargest(5)
top_bowlers = df[df['wicket_kind'].isin(BOWLER_WICKETS)].groupby('bowler').size().nlargest(5)
""",
            language="python",
        )

    with st.expander("🧹 Data cleaning rules"):
        st.markdown(
            f"""
- **Over filter**: only normal T20 deliveries kept (`0 ≤ over ≤ 19`). Defensive against super-over rows.
- **Result filter**: rows with null `winner` are dropped. This dataset has 0 such matches; logic exists for robustness.
- **Bowler wicket allowlist**: `{sorted(BOWLER_WICKETS)}`. Run-outs, retired hurt, obstructing the field, retired out are not credited to bowlers.
- **Phase boundaries**: Powerplay 0–5 · Middle 6–14 · Death 15–19.
- **Phase totals**: grouped by `match_id + batting_team + phase`, then averaged. Chasing teams that finish early are not artificially extrapolated to 20 overs.
- **Team renames** (Kings XI ↔ Punjab Kings, Delhi Daredevils ↔ Capitals, Rising Pune Supergiant ↔ Supergiants): irrelevant — leaderboards group by player, toss% compares within a single match.
"""
        )

    with st.expander("🩺 Dataset health check"):
        st.markdown(
            f"""
- **Dataset rows (raw)**: {method['dataset_rows']:,}
- **Distinct matches in dataset (across all seasons)**: {method['matches_included'] + method['matches_excluded']:,}
- **Matches included** ({scope_seasons_text}): {method['matches_included']:,}
- **Matches excluded** (outside selected scope): {method['matches_excluded']:,}
- **No-result matches in scope**: 0
- **Super-over rows in scope**: 0 (over > 19 filter would catch any)
- **Bowler-credit ratio**: {method['bowler_credited_wickets']:,} of {method['all_dismissals']:,} dismissals ({method['bowler_credit_ratio_pct']}%)
"""
        )

if judge_mode:
    st.markdown("</div>", unsafe_allow_html=True)
