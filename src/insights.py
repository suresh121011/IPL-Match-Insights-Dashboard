"""Generate the surprising-insight sentence + downloadable insights.md and summary.csv.

All numbers are interpolated at runtime from real computed stats — no hardcoded values.
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from .analysis import PhaseStats, TossStats, PHASE_ORDER


def surprising_insight(toss: TossStats, phase: PhaseStats) -> str:
    expected_phase = "death overs"  # most fans' default assumption
    surprise_clause = (
        f"not the {expected_phase}, where most expect matches to be decided"
        if phase.decisive_phase.lower() != "death"
        else "matching the conventional wisdom"
    )
    return (
        f"Surprising finding: toss winners won only **{toss.toss_pct}%** of "
        f"{toss.n_matches} matches across IPL 2021–2025 — just **{toss.delta_from_coin_flip:+.1f} "
        f"percentage points** from a coin flip — while the biggest run gap between winning and "
        f"losing teams was in the **{phase.decisive_phase} overs ({phase.decisive_gap:+.1f} runs)**, "
        f"{surprise_clause}."
    )


def build_insights_markdown(
    toss: TossStats,
    phase: PhaseStats,
    top_batters: pd.DataFrame,
    top_bowlers: pd.DataFrame,
    method: dict,
) -> str:
    avg = phase.avg
    counts = phase.counts
    headline = surprising_insight(toss, phase)

    md = []
    md.append("# IPL Crunch 26 — Insights\n")
    md.append("**Analysis window:** IPL 2021–2025 (5 latest complete seasons; 2026 excluded — partial).\n")
    md.append("\n## Surprising Finding\n")
    md.append(f"> {headline}\n")

    md.append("\n## Q1 — Toss impact\n")
    md.append(f"- Matches analyzed: **{toss.n_matches}**")
    md.append(f"- Toss winner went on to win the match: **{toss.toss_pct}%**")
    md.append(f"- Toss winner lost the match: **{toss.loss_pct}%**")
    md.append(f"- Delta from a coin flip: **{toss.delta_from_coin_flip:+.1f} percentage points**")
    md.append("\n**Verdict:** Winning the toss buys only a tiny edge, not a victory.\n")

    md.append("\n## Q2 — Phase impact (average runs per innings)\n")
    md.append("| Phase | Winning team | Losing team | Gap | Innings (W / L) |")
    md.append("|---|---:|---:|---:|---:|")
    for p in PHASE_ORDER:
        md.append(
            f"| {p} | {avg.loc[p, 'Winning team']} | {avg.loc[p, 'Losing team']} | "
            f"+{phase.gap[p]} | {counts.loc[p, 'Winning team']} / {counts.loc[p, 'Losing team']} |"
        )
    md.append(
        f"\n**Decisive phase:** **{phase.decisive_phase}** "
        f"(gap of {phase.decisive_gap} runs between winning and losing teams).\n"
    )
    md.append(
        "_Note: groupings are at `match_id + batting_team + phase`. Chasing teams that finish "
        "before the death overs are correctly excluded from death-overs averages, so the numbers "
        "represent actual phase contribution, not extrapolated 20-over totals._\n"
    )

    md.append("\n## Q3 — Top performers (5 seasons)\n")
    md.append("### Top 5 Batters (by runs)")
    md.append("| # | Batter | Runs |")
    md.append("|---:|---|---:|")
    for i, row in enumerate(top_batters.itertuples(index=False), 1):
        md.append(f"| {i} | {row.Batter} | {row.Runs:,} |")
    md.append("\n### Top 5 Bowlers (by wickets, bowler-credited only)")
    md.append("| # | Bowler | Wickets |")
    md.append("|---:|---|---:|")
    for i, row in enumerate(top_bowlers.itertuples(index=False), 1):
        md.append(f"| {i} | {row.Bowler} | {row.Wickets} |")
    md.append(
        "\n_Wickets credited only when `wicket_kind` is bowled / caught / c&b / lbw / stumped / "
        "hit wicket. Run-outs are excluded._\n"
    )

    md.append("\n## Methodology & Data Checks\n")
    for k, v in method.items():
        md.append(f"- **{k.replace('_', ' ').title()}:** {v}")
    md.append("")
    return "\n".join(md)


def build_summary_csv(
    toss: TossStats,
    phase: PhaseStats,
    top_batters: pd.DataFrame,
    top_bowlers: pd.DataFrame,
) -> str:
    rows = [("metric", "value")]
    rows.append(("toss_winner_win_pct", f"{toss.toss_pct}"))
    rows.append(("toss_winner_lose_pct", f"{toss.loss_pct}"))
    rows.append(("matches_analyzed", str(toss.n_matches)))
    rows.append(("toss_delta_from_coinflip_pp", f"{toss.delta_from_coin_flip}"))
    for p in PHASE_ORDER:
        rows.append((f"avg_runs_winning_{p.lower()}", f"{phase.avg.loc[p, 'Winning team']}"))
        rows.append((f"avg_runs_losing_{p.lower()}",  f"{phase.avg.loc[p, 'Losing team']}"))
        rows.append((f"innings_count_winning_{p.lower()}", f"{phase.counts.loc[p, 'Winning team']}"))
        rows.append((f"innings_count_losing_{p.lower()}",  f"{phase.counts.loc[p, 'Losing team']}"))
        rows.append((f"gap_{p.lower()}", f"{phase.gap[p]}"))
    rows.append(("decisive_phase", phase.decisive_phase))
    rows.append(("decisive_gap_runs", f"{phase.decisive_gap}"))
    rows.append(("decisive_ratio_vs_toss", f"{phase.ratio_vs_toss}"))
    for i, r in enumerate(top_batters.itertuples(index=False), 1):
        rows.append((f"top_batter_{i}", f"{r.Batter}"))
        rows.append((f"top_batter_{i}_runs", f"{r.Runs}"))
    for i, r in enumerate(top_bowlers.itertuples(index=False), 1):
        rows.append((f"top_bowler_{i}", f"{r.Bowler}"))
        rows.append((f"top_bowler_{i}_wickets", f"{r.Wickets}"))
    buf = io.StringIO()
    pd.DataFrame(rows[1:], columns=rows[0]).to_csv(buf, index=False)
    return buf.getvalue()


def write_outputs_to_disk(
    md_text: str,
    csv_text: str,
    md_path: str | Path = "insights.md",
    csv_path: str | Path = "data/processed/summary.csv",
) -> None:
    Path(md_path).write_text(md_text, encoding="utf-8")
    Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
    Path(csv_path).write_text(csv_text, encoding="utf-8")
