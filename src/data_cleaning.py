"""Clean / shape the raw ball-by-ball DataFrame."""
from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

SELECTED_SEASONS = ["2021", "2022", "2023", "2024", "2025"]

PHASE_LABELS = ["Powerplay", "Middle", "Death"]
PHASE_BINS = [-1, 5, 14, 19]


def filter_normal_overs(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["over"].between(0, 19, inclusive="both")].copy()


def filter_seasons(df: pd.DataFrame, seasons: Iterable[str] = SELECTED_SEASONS) -> pd.DataFrame:
    return df[df["season"].astype(str).isin(list(seasons))].copy()


def filter_valid_results(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["winner"].notna() & (df["winner"].astype(str).str.strip() != "")].copy()


def add_phase(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["phase"] = pd.cut(
        df["over"],
        bins=PHASE_BINS,
        labels=PHASE_LABELS,
        ordered=True,
    )
    return df


def add_team_outcome(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["team_outcome"] = np.where(
        df["batting_team"] == df["winner"], "Winning team", "Losing team"
    )
    return df


def detect_complete_seasons(df: pd.DataFrame, min_matches: int = 50, n: int = 5) -> list[str]:
    """Helper logic — not used by default. Returns top-n seasons with >= min_matches."""
    counts = df.groupby("season")["match_id"].nunique().sort_index()
    complete = counts[counts >= min_matches]
    return complete.sort_values(ascending=False).head(n).index.astype(str).sort_values().tolist()


def prepare(df: pd.DataFrame, seasons: Iterable[str] = SELECTED_SEASONS) -> pd.DataFrame:
    """One-shot pipeline: overs 0-19, valid winners, selected seasons, phase + team_outcome cols."""
    df = filter_normal_overs(df)
    df = filter_valid_results(df)
    df = filter_seasons(df, seasons)
    df = add_phase(df)
    df = add_team_outcome(df)
    return df
