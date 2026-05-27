# 🏏 IPL Crunch 26 — What Really Wins IPL Matches?

A premium, judge-friendly Streamlit dashboard that answers three questions about the IPL with numbers — and surfaces one genuinely surprising finding from the data.

> **Analysis covers IPL 2021–2025.** IPL 2026 is excluded because it is partial.

---

## How to run

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

> Use `python -m streamlit` rather than the bare `streamlit` command — on Windows installs the entry point isn't always on PATH.

Open the URL Streamlit prints (default <http://localhost:8501>).

For a console-only sanity check:

```bash
python -m src.analysis
```

---

## The problem

> Everyone has IPL opinions. We back ours with numbers.

The dashboard answers:

1. **Do teams that win the toss actually win more matches?**
2. **Which phase — powerplay, middle, or death overs — is most linked to winning?**
3. **Who are the top 5 batters and top 5 bowlers across 5 seasons?**

Judged on:

- 34% — Answers correct and backed by data
- 33% — Charts clear enough for anyone to read
- 33% — Surprising finding is actually surprising

---

## Dashboard features

The dashboard is built as a **Sports Analytics Studio** — a hybrid look that pairs a premium navy shell with high-contrast light chart cards so a non-data-viz judge can absorb each section in under 5 seconds.

**Visual system:**

- **Navy shell** — page background, sidebar, and hero card. Stadium-style gradient (`#0a1628 → #142847`), amber scope badge, white text.
- **Light chart cards** — Executive Summary, KPI cards, every chart section, the Why-panel and Why-No-ML card all sit on white (`#FFFFFF`) surfaces with a `1px #E5EBF5` border and a soft `0 6px 24px rgba(20,40,71,0.10)` shadow. Body text is dark navy (`#142847`).
- **Surprise-finding hero** stays on the navy gradient with amber-bordered sub-cells for emphasis at the bottom of the page.
- **Accent palette**: electric blue (primary), green (winning team), coral (losing team), amber/gold (decisive insight), pink (bowler highlights).

**Page sections** (top to bottom):

1. **🏏 Hero** — title, subtitle, IPL 2021–2025 scope badge, dataset note.
2. **🎯 Executive Summary** — three large light cards summarising toss impact, decisive phase, and top performers. All values are computed at runtime.
3. **📊 Seven KPI cards** — seasons, matches, balls, total runs, total wickets, toss-winner win-rate, decisive phase. Numbers use tabular figures and `nowrap` so large values like `121,218` don't break across lines.
4. **💡 Insight callout** — one-line surprising finding.
5. **🪙 Chart 1 — Toss impact** — exactly two bars (toss winner vs toss loser), 50% coin-flip reference line, `±pp vs coin flip` annotation, advantage badge, Result / Meaning / Judge takeaway block.
6. **⚡ Chart 2 — Phase impact** — grouped bars by phase × winning/losing team with **gap labels above each phase pair**, a strengthened "Most decisive phase" callout, plus the Result / Meaning / Judge takeaway block and the What happened / Why matters / What surprised story trio. The supplementary **phase-gap chart + innings-count table** appears in default view and is hidden in Judge mode.
7. **🏏 Top performers** — horizontal bar charts with extra left margin so long names don't clip, rank tables with `#1` highlighted, and a clearly visible bowler-credit footnote.
8. **✅ Why this solution works** — light panel with five check-mark bullets explaining the methodology choices (match-level toss logic, team-phase totals, bowler-credit wickets, latest-5-seasons window, runtime-only numbers). Visible in Judge mode too.
9. **✨ Surprising-finding hero** — large navy-gradient card with the headline + three sub-paragraphs (*Why this surprised us · What it says about IPL strategy · How the data supports it*).
10. **🚫 Why no ML?** — explainer card (default view only) noting that the rubric allocates 0% to ML and that focus stays on correct answers, clear charts, and a surprising finding.
11. **⬇️ Downloads + 🧪 Expanders** — `insights.md`, `summary.csv`, plus *How this answers*, *Methodology & formulas*, *Data cleaning rules*, *Dataset health check*. Hidden in Judge mode.

**Judge mode** — sidebar toggle that streamlines the layout for a <2-minute scan: hides the phase-gap subchart, the Why-No-ML card, the downloads, and the four expanders. Keeps the Hero, Executive Summary, KPIs, both required charts with their takeaway blocks, the Top Performers, the Why-this-solution-works panel, and the Surprising-Finding hero.

**Sidebar controls** — analysis mode (Full 5 seasons / Season-wise), season selector (active only in season-wise), Judge mode toggle, Reset filters. Season-wise mode recomputes every chart, callout, and Executive Summary card.

---

## Approach

- Read the raw ball-by-ball CSV (~290k rows, 19 seasons in the dataset).
- Filter to **overs 0–19** (normal T20 deliveries; defensive against any super-over rows).
- Filter to the **five most recent complete seasons** (2021–2025). Auto-detection helper exists in `src/data_cleaning.py` but the submission uses the fixed window.
- Drop rows with a null `winner` (none in this dataset; logic exists for robustness).
- Compute the four answers, render the charts, and surface one insight.

### Phase boundaries

`over` is 0-indexed (`min=0, max=19`):

- **Powerplay**: overs 0–5
- **Middle**: overs 6–14
- **Death**: overs 15–19

### Formulas

```python
# 1. Toss impact
matches = df.drop_duplicates('match_id')[['toss_winner','winner']]
toss_pct = (matches['toss_winner'] == matches['winner']).mean() * 100

# 2. Phase impact — group by match_id + batting_team + phase, then average
df['phase'] = pd.cut(df['over'], bins=[-1,5,14,19], labels=['Powerplay','Middle','Death'])
inn_phase  = df.groupby(['match_id','batting_team','phase'])['runs_total'].sum().reset_index()
# label each (match, batting_team) as Winning or Losing team, then mean
decisive   = (phase_avg['Winning team'] - phase_avg['Losing team']).idxmax()

# 3a. Top batters
top_batters = df.groupby('batter')['runs_batter'].sum().nlargest(5)

# 3b. Top bowlers (bowler-credited wickets only)
BOWLER_WICKETS = {'caught','bowled','lbw','stumped','caught and bowled','hit wicket'}
top_bowlers = df[df.wicket_kind.isin(BOWLER_WICKETS)].groupby('bowler').size().nlargest(5)
```

### Bowler wicket credit (the #1 correctness trap)

Wickets are credited to the bowler **only** when `wicket_kind` is one of:

`bowled, caught, caught and bowled, lbw, stumped, hit wicket`

Run-outs, retired hurt, obstructing the field, and retired out are **not** credited to the bowler. Many online IPL leaderboards get this wrong.

### Phase total caveat (chasing teams)

Phase totals are grouped at `match_id + batting_team + phase` then averaged. Chasing teams that finish before the death overs are correctly excluded from death-overs averages — figures reflect actual phase contribution, not extrapolated 20-over totals. The dashboard surfaces the innings count per phase so this is visible, not buried.

---

## Why no ML

The rubric awards zero points for ML. A predictive model would consume demo time without earning rubric points, and would dilute the focus on the three things that *are* graded:

1. correctness
2. chart clarity
3. genuine surprise

The effort goes into premium UI, KPI cards, chart annotations, judge mode, methodology transparency, and a strong final insight — all of which support the three rubric criteria.

---

## How the visual storytelling supports the judging criteria

| Rubric | How the dashboard supports it |
|---|---|
| **34% Correct answers** | Every shown number is computed at runtime from the CSV. Bowler-credit allowlist eliminates the run-out trap. Phase totals correctly handle chasing teams that finish early. Methodology & data-health expanders make the math auditable. |
| **33% Chart clarity** | Two crisp required charts with data labels, large fonts, coin-flip reference, decisive-phase annotation, advantage badge. Plus secondary phase-gap chart, rank tables with inline bars, and Result / Meaning / Judge takeaway blocks under every chart. |
| **33% Surprising finding** | Top-of-page callout *and* a large surprising-finding hero card with three sub-paragraphs (why it surprised us, what it says about strategy, how the data supports it). All numbers are calculated at runtime — the surprise is real. |

---

## Project structure

```
IPL_CRUNCH_HACKATHON/
├── data/
│   ├── raw/ipl_matches.csv      # source dataset
│   └── processed/summary.csv    # generated at runtime
├── src/
│   ├── data_loader.py           # CSV loader + cache
│   ├── data_cleaning.py         # filters, phase column, team_outcome column
│   ├── analysis.py              # toss/phase/top stats + methodology metrics
│   ├── charts.py                # 5 Plotly figures (light Sports-Analytics template)
│   ├── insights.py              # surprising-insight sentence + markdown + CSV writers
│   ├── theme.py                 # color tokens, hybrid CSS, dark + light Plotly templates
│   ├── ui_components.py         # KPI cards, exec summary, rank tables, RMT blocks, why panel, no-ML card, surprise hero
│   └── storytelling.py          # narrative generators (interpolated values)
├── app.py                       # Streamlit dashboard
├── insights.md                  # generated at runtime
├── requirements.txt
└── README.md
```

---

## Screenshots

Add screenshots after running locally:

```bash
python -m streamlit run app.py
# then take screenshots of:
#   1. default view (judge mode off) — shows the hero + 7 KPI cards + insight callout
#   2. judge mode on  — collapsed expanders, larger fonts
#   3. season-wise (e.g. 2023) — scope badge updated, leaderboards recomputed
```

Place them under `docs/screenshots/` and link here.

---

## Notes

- All numbers shown in the dashboard, `insights.md`, and `summary.csv` are computed at runtime from the CSV. No hardcoded values.
- The hybrid Sports Analytics Studio theme uses CSS `backdrop-filter` for the navy shell — falls back to a translucent navy on browsers that don't support it. Light chart cards use plain box-shadow + 1px borders so they render identically everywhere.
