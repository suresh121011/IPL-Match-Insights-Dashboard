"""Core analysis: toss impact, phase impact, top performers."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

BOWLER_WICKETS = {
    "caught",
    "bowled",
    "lbw",
    "stumped",
    "caught and bowled",
    "hit wicket",
}

PHASE_ORDER = ["Powerplay", "Middle", "Death"]
TEAM_ORDER = ["Winning team", "Losing team"]


@dataclass
class TossStats:
    toss_pct: float           # % of matches where toss winner also won
    loss_pct: float           # % of matches where toss winner lost
    n_matches: int
    delta_from_coin_flip: float  # toss_pct - 50.0


@dataclass
class PhaseStats:
    avg: pd.DataFrame             # rows = phase, cols = team_outcome, values = avg runs
    counts: pd.DataFrame          # rows = phase, cols = team_outcome, values = innings count
    gap: pd.Series                # phase -> winning_avg - losing_avg
    decisive_phase: str
    decisive_gap: float
    ratio_vs_toss: float          # decisive_gap / max(0.1, toss delta) — informational


def toss_stats(df_prepared: pd.DataFrame) -> TossStats:
    matches = (
        df_prepared.drop_duplicates("match_id")[["match_id", "toss_winner", "winner"]]
        .dropna()
    )
    won = (matches["toss_winner"] == matches["winner"]).mean() * 100
    n = len(matches)
    return TossStats(
        toss_pct=round(won, 1),
        loss_pct=round(100 - won, 1),
        n_matches=int(n),
        delta_from_coin_flip=round(won - 50.0, 1),
    )


def phase_stats(df_prepared: pd.DataFrame) -> PhaseStats:
    inn = (
        df_prepared.groupby(
            ["match_id", "batting_team", "phase"], observed=True
        )["runs_total"]
        .sum()
        .reset_index()
    )
    # label each (match, batting_team) as winning vs losing
    mw = df_prepared.drop_duplicates("match_id").set_index("match_id")["winner"]
    inn["team_outcome"] = np.where(
        inn["batting_team"] == inn["match_id"].map(mw),
        "Winning team",
        "Losing team",
    )

    avg = (
        inn.groupby(["phase", "team_outcome"], observed=True)["runs_total"]
        .mean()
        .unstack("team_outcome")
        .reindex(index=PHASE_ORDER, columns=TEAM_ORDER)
        .round(1)
    )
    counts = (
        inn.groupby(["phase", "team_outcome"], observed=True)
        .size()
        .unstack("team_outcome")
        .reindex(index=PHASE_ORDER, columns=TEAM_ORDER)
        .fillna(0)
        .astype(int)
    )
    gap = (avg["Winning team"] - avg["Losing team"]).round(1)
    decisive_phase = str(gap.idxmax())
    decisive_gap = float(gap.max())

    return PhaseStats(
        avg=avg,
        counts=counts,
        gap=gap,
        decisive_phase=decisive_phase,
        decisive_gap=decisive_gap,
        ratio_vs_toss=0.0,  # filled in downstream when both stats are known
    )


def attach_ratio(phase: PhaseStats, toss: TossStats) -> PhaseStats:
    """Compute decisive_gap / max(toss delta, 0.1) — informational ratio."""
    denom = max(abs(toss.delta_from_coin_flip), 0.1)
    phase.ratio_vs_toss = round(phase.decisive_gap / denom, 1)
    return phase


def top_batters(df_prepared: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    s = (
        df_prepared.groupby("batter")["runs_batter"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .astype(int)
    )
    return s.rename_axis("Batter").reset_index(name="Runs")


def top_bowlers(df_prepared: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    w = df_prepared[df_prepared["wicket_kind"].isin(BOWLER_WICKETS)]
    s = (
        w.groupby("bowler")
        .size()
        .sort_values(ascending=False)
        .head(n)
        .astype(int)
    )
    return s.rename_axis("Bowler").reset_index(name="Wickets")


def methodology_stats(df_raw: pd.DataFrame, df_prepared: pd.DataFrame, seasons: list[str]) -> dict:
    total_matches = int(df_raw["match_id"].nunique())
    included_matches = int(df_prepared["match_id"].nunique())
    excluded_matches = total_matches - included_matches
    bowler_credited = int(
        df_prepared[df_prepared["wicket_kind"].isin(BOWLER_WICKETS)].shape[0]
    )
    all_dismissals = int(df_prepared["wicket_kind"].notna().sum())
    return {
        "dataset_rows": int(len(df_raw)),
        "seasons_selected": ", ".join(seasons),
        "matches_included": included_matches,
        "matches_excluded": excluded_matches,
        "over_filter": "Overs 0–19 only (normal T20 deliveries; super-over rows excluded if present)",
        "phase_boundaries": "Powerplay 0–5 · Middle 6–14 · Death 15–19",
        "bowler_credit_rules": "Allowlist: bowled, caught, c&b, lbw, stumped, hit wicket. Run-outs excluded.",
        "no_result_handling": "Rows with null winner are dropped; this dataset has 0 such matches.",
        "bowler_credited_wickets": bowler_credited,
        "all_dismissals": all_dismissals,
        "bowler_credit_ratio_pct": round(100 * bowler_credited / max(all_dismissals, 1), 1),
    }


def run_sanity_prints(csv_path: str | None = None) -> None:
    """Standalone sanity-check entrypoint: `python -m src.analysis`."""
    from .data_loader import load_matches, DEFAULT_PATH
    from .data_cleaning import prepare, SELECTED_SEASONS

    df_raw = load_matches(csv_path or DEFAULT_PATH)
    df = prepare(df_raw, SELECTED_SEASONS)

    t = toss_stats(df)
    p = phase_stats(df)
    p = attach_ratio(p, t)
    print("=== Toss ===")
    print(f"  matches analyzed : {t.n_matches}")
    print(f"  toss winner won %: {t.toss_pct}")
    print(f"  delta vs coin flip: {t.delta_from_coin_flip} pp")

    print("\n=== Phase averages (runs per innings reaching that phase) ===")
    print(p.avg)
    print("\nInnings counts per phase:")
    print(p.counts)
    print(f"\nGap (Winning - Losing): {p.gap.to_dict()}")
    print(f"Decisive phase: {p.decisive_phase} ({p.decisive_gap} runs)")
    print(f"Ratio vs toss delta: {p.ratio_vs_toss}x")

    print("\n=== Top 5 batters ===")
    print(top_batters(df))
    print("\n=== Top 5 bowlers ===")
    print(top_bowlers(df))


if __name__ == "__main__":
    run_sanity_prints()
