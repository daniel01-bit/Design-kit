# DESIGN.md: how every dashboard looks and behaves

One look for every project. If a rule here and a project disagree, the project
adds an exception to its own `DESIGN.md`; it does not edit colours locally.

Code lives in `designkit/`. Tokens (colours, type, spacing) live **only** in
`designkit/tokens.py` and `.streamlit/config.toml`.

---

## 1. Principles

1. **Answer first.** A reader should get the page's main answer within 5 seconds,
   without scrolling: the headline numbers sit at the top.
2. **Every number has context.** A value comes with its unit, its comparison
   (vs what, over what period) and when it was last updated.
3. **Say what is true, including "no data".** Missing, stale or failed data is
   shown plainly; it is never hidden or replaced with zeros.
4. **Calm by default.** Neutral surfaces, one accent colour. Colour is used for
   meaning (up, down, status, series), never for decoration.
5. **Plain words.** Write for a smart reader outside the project. Any technical
   term (Brier, Sharpe, rank IC) gets a one-line `help=` tooltip.

## 2. Page anatomy (top to bottom)

| Order | Block | Component | Rule |
| --- | --- | --- | --- |
| 1 | Header | `page.header()` | Title, one-line subtitle, freshness badge, status badge |
| 2 | Filters | `st.columns` row of selectboxes / date range | One row, above everything they filter. Sidebar is for navigation and settings only |
| 3 | Headline numbers | `page.kpis()` | 3-5 KPIs. More than 5 means there is no headline |
| 4 | Main chart | `page.section()` + `page.chart()` | One chart that answers the page's question |
| 5 | Detail | `page.section()` + `st.dataframe` | The rows behind the chart |
| 6 | Notes | `page.source()` | Source + update time under every chart and table |

Layout: `layout="wide"`, content max width 1280px. Use `st.columns` for at most
3 side-by-side blocks; on phones Streamlit stacks them, so order them by importance.

## 3. Colour

All values in `designkit/tokens.py`. Never type a hex code in a project.

| Role | Light | Dark | Use |
| --- | --- | --- | --- |
| Page | `#f9f9f9` | `#0b0b0b` | App background |
| Surface | `#ffffff` | `#191919` | Cards, sidebar, chart background |
| Border | `#e3e3e3` | `#303030` | 1px hairlines |
| Text | `#191919` | `#efefef` | Body text, values |
| Muted text | `#666666` | `#9c9c9c` | Labels, captions, units, axes |
| Primary | `#2370cd` | `#2370cd` | Primary button, focus, selected tab. One primary action per page |
| Up (text) | `#006c10` | `#53c556` | Gains, good changes |
| Down (text) | `#b3261e` | `#f07a7a` | Losses, bad changes |

Status tones (badges, callouts): `good`, `warning`, `critical`, `info`, `neutral`.
Each always shows an **icon and a word**. Never a coloured dot alone.

All text colours pass WCAG AA (4.5:1) on their surface.

**Up/down depends on meaning, not sign.** A falling drawdown or cost is good:
use `fmt.delta(x, good_when="down")`.

## 4. Typography

- One family everywhere: **IBM Plex Sans Thai** (Thai + Latin), system sans as fallback.
- Sizes (px): caption 12 · small 14 · body 16 · h3 20 · h2 24 · h1 30 · KPI value 28.
- Weights: 400 body, 500 labels, 600-700 headings and values.
- Sentence case for titles and buttons ("Run backtest", not "RUN BACKTEST").
- Numbers in tables use tabular figures (aligned digits); this is set in the CSS.

## 5. Spacing and shape

- Spacing scale (px): 4, 8, 12, 16, 24, 32, 48. Nothing in between.
- Inside cards: 16px. Between cards: 16px. Between sections: 32px.
- Corner radius: 10px for cards, 6px for small items, pill for badges.
- No drop shadows. Separation comes from a 1px border and the surface colour.

## 6. Numbers and text (use `designkit.fmt`)

| Data | Function | Example |
| --- | --- | --- |
| Count | `fmt.num(x)` | `1,234` |
| Big number in a KPI | `fmt.compact(x)` | `1.3M` |
| Percent (fraction in) | `fmt.pct(0.052)` | `5.2%` |
| Money | `fmt.money(x, "THB")` | `฿1,234.50`, `-$12.00` |
| Change | `fmt.delta(0.012)` | `▲ +1.2%` (good) |
| Percentage-point change | `fmt.delta(0.004, kind="pp")` | `▲ +0.4 pp` |
| Time | `fmt.when(ts)` | `13 Dec 2026, 09:30 (+07)` |
| Relative time | `fmt.ago(ts)` | `3 h ago` |
| Missing | any of the above | `—` |

- Percent: 1 decimal by default; 2 only when differences are that small.
- Always say the period and the benchmark: "+1.2% vs SPY, 30 days".
- Times are shown in Asia/Bangkok with the offset.

## 7. Charts (use `designkit.charts`)

1. **Pick the form by the job.** Change over time: line. Compare categories: bar
   (horizontal if labels are long). Part of a whole: stacked bar. One number:
   KPI tile, not a chart. **No pie or donut charts, no 3D, no gauges.**
2. **The title states the takeaway**, the subtitle states the unit:
   "Signals beat random picks in 2 of 9 years" / "Hit rate, %, 2017-2026".
3. **One y-axis.** Two units means two charts. Never a dual axis.
4. **Series colours in fixed order** from `tokens.CATEGORICAL`, at most 8.
   Build the mapping once with `charts.entity_colors(all_names)` so a ticker
   keeps its colour when filters change. Series 9+ fold into "Other".
5. Thin marks: 2px lines, bars with 4px rounded tops, markers >= 8px.
   Gridlines light and horizontal only.
6. A legend for 2+ series; for up to 4 lines, also label line ends directly.
7. Gains/losses in charts: `charts.up_down()`, never the series colours.
8. Every chart has hover tooltips with formatted values, and a table view
   nearby (expander "Show data") so nothing depends on colour or hover alone.
9. Under every chart: `page.source("Yahoo Finance", updated)`.

## 8. Tables

- `st.dataframe(..., hide_index=True)` with `tables.styled()` for formats.
- Right-align numbers (default), left-align text. Units in the column header:
  "Return (5d)", "Value (฿)".
- Signed columns are coloured up/down **and** keep the +/- sign.
- Sort by the column that answers the question (e.g. return, descending).
- More than ~50 rows: add a search box or a filter above, not pagination.

## 9. States: every data block has all four

| State | How |
| --- | --- |
| Loading | `with st.spinner("Loading prices…"):` around slow calls |
| Empty | `page.empty("No signals today", "The market was closed. Next run: Mon 08:30.")` |
| Error | `page.error("Could not load prices", "Yahoo Finance did not respond.")`. Log the traceback; never show it |
| Stale | `page.freshness(updated)` turns into a warning badge after 26 h |

## 10. Interaction

- Filters: one row above the content, with sensible defaults (last 30 days, all
  tickers). The page must be useful before anyone touches a filter.
- One primary button per page (`type="primary"`); others are secondary.
- Destructive or slow actions ask for confirmation and show progress.
- Use `st.cache_data(ttl=...)` for data loads; never fetch inside a loop over widgets.

## 11. Accessibility checklist

- [ ] Meaning never depends on colour alone (icon + word, sign, label)
- [ ] Text contrast >= 4.5:1 (tokens already pass; do not invent colours)
- [ ] Every chart has a text title and a data table option
- [ ] Works at 390px wide (phone) and in dark mode
- [ ] Every input has a visible label

## 12. Do not

- Type hex codes, font sizes or spacing values in a project (use tokens)
- Use pie/donut charts, dual axes, rainbow colour scales, 3D
- Show raw tracebacks, `NaN`, `None` or `-0.0%` to users
- Put more than 5 KPIs or more than 2 charts above the fold
- Use emoji as status (use `page.badge`)
- Add shadows, gradients or animated backgrounds to data pages

## 13. Definition of done for a page

1. Main answer visible without scrolling, in under 5 seconds
2. Header shows freshness; every chart/table shows its source
3. Loading, empty, error and stale states all tested (switch the data off once)
4. Checked in light and dark mode, and at 390px width
5. No hard-coded colours (`grep -n "#[0-9a-fA-F]\{6\}" app/` finds none)
