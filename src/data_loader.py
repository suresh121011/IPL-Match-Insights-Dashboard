"""Load the raw IPL ball-by-ball CSV."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "ipl_matches.csv"


def load_matches(path: str | Path = DEFAULT_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    df["season"] = df["season"].astype(str)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def try_streamlit_cache(fn):
    try:
        import streamlit as st
        return st.cache_data(show_spinner=False)(fn)
    except Exception:
        return fn


load_matches_cached = try_streamlit_cache(load_matches)
