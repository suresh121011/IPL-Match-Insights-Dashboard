# IPL Crunch 26 — Insights

**Analysis window:** IPL 2021–2025 (5 latest complete seasons; 2026 excluded — partial).


## Surprising Finding

> Surprising finding: toss winners won only **50.4%** of 353 matches across IPL 2021–2025 — just **+0.4 percentage points** from a coin flip — while the biggest run gap between winning and losing teams was in the **Middle overs (+7.8 runs)**, not the death overs, where most expect matches to be decided.


## Q1 — Toss impact

- Matches analyzed: **353**
- Toss winner went on to win the match: **50.4%**
- Toss winner lost the match: **49.6%**
- Delta from a coin flip: **+0.4 percentage points**

**Verdict:** Winning the toss buys only a tiny edge, not a victory.


## Q2 — Phase impact (average runs per innings)

| Phase | Winning team | Losing team | Gap | Innings (W / L) |
|---|---:|---:|---:|---:|
| Powerplay | 55.2 | 49.2 | +6.0 | 347 / 356 |
| Middle | 78.8 | 71.0 | +7.8 | 347 / 355 |
| Death | 49.2 | 45.4 | +3.8 | 328 / 349 |

**Decisive phase:** **Middle** (gap of 7.8 runs between winning and losing teams).

_Note: groupings are at `match_id + batting_team + phase`. Chasing teams that finish before the death overs are correctly excluded from death-overs averages, so the numbers represent actual phase contribution, not extrapolated 20-over totals._


## Q3 — Top performers (5 seasons)

### Top 5 Batters (by runs)
| # | Batter | Runs |
|---:|---|---:|
| 1 | Shubman Gill | 2,927 |
| 2 | V Kohli | 2,783 |
| 3 | KL Rahul | 2,582 |
| 4 | F du Plessis | 2,471 |
| 5 | JC Buttler | 2,406 |

### Top 5 Bowlers (by wickets, bowler-credited only)
| # | Bowler | Wickets |
|---:|---|---:|
| 1 | HV Patel | 105 |
| 2 | YS Chahal | 100 |
| 3 | Arshdeep Singh | 85 |
| 4 | Rashid Khan | 83 |
| 5 | CV Varun | 82 |

_Wickets credited only when `wicket_kind` is bowled / caught / c&b / lbw / stumped / hit wicket. Run-outs are excluded._


## Methodology & Data Checks

- **Dataset Rows:** 289673
- **Seasons Selected:** 2021, 2022, 2023, 2024, 2025
- **Matches Included:** 353
- **Matches Excluded:** 865
- **Over Filter:** Overs 0–19 only (normal T20 deliveries; super-over rows excluded if present)
- **Phase Boundaries:** Powerplay 0–5 · Middle 6–14 · Death 15–19
- **Bowler Credit Rules:** Allowlist: bowled, caught, c&b, lbw, stumped, hit wicket. Run-outs excluded.
- **No Result Handling:** Rows with null winner are dropped; this dataset has 0 such matches.
- **Bowler Credited Wickets:** 4036
- **All Dismissals:** 4301
- **Bowler Credit Ratio Pct:** 93.8
