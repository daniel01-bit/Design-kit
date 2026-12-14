"""Write preview.html: every component in light and dark, without Streamlit.

    python scripts/preview.py && open preview.html
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from designkit import components as c, fmt  # noqa: E402
from designkit.components import KPI, Status  # noqa: E402
from designkit.css import stylesheet  # noqa: E402
from designkit.tokens import PALETTES  # noqa: E402

now = datetime.now(timezone.utc)


def panel(mode: str) -> str:
    p = PALETTES[mode]
    parts = [
        c.page_header("Portfolio overview", "Paper portfolio vs SPY. Prices are end of day.", "trading-sim",
                      [c.freshness(now - timedelta(hours=2)), Status("Paper trading", "info")]),
        c.kpi_grid([
            KPI("Portfolio value", fmt.money(1_284_530, digits=0), fmt.delta(0.0123), "today"),
            KPI("Return vs SPY", fmt.pct(0.021, signed=True), fmt.delta(0.004, kind="pp"), "30 days"),
            KPI("Max drawdown", fmt.pct(0.084), fmt.delta(-0.012, kind="pp", good_when="down"), "smaller is better"),
            KPI("Open positions", fmt.num(7), None, "of 10 allowed"),
        ]),
        c.section("NVDA led the period; the portfolio stayed close to SPY", "Value of 100 invested at the start"),
        '<div style="height:120px;border:1px solid var(--dk-border);border-radius:10px;background:var(--dk-surface);'
        'display:grid;place-items:center;color:var(--dk-muted);font-size:13px">chart area</div>',
        c.source_note("Yahoo Finance", now - timedelta(hours=2)),
        c.section("States"),
        '<div class="dk dk-meta">' + "".join(c.badge(t, tone) for t, tone in
            [("Passed", "good"), ("Check", "warning"), ("Failed", "critical"), ("Beta", "info"), ("Draft", "neutral")])
        + "</div><br>",
        c.callout("Backtest finished", "16 sources tested; 1 passed the Holm correction.", "good"),
        c.callout("Stale: updated 3 days ago", "The daily job has not run since Thursday.", "warning"),
        c.error_state("Could not load prices", "Yahoo Finance did not respond."),
        c.empty_state("No signals today", "The market was closed. Next run: Mon 08:30."),
    ]
    return (f'<section class="mode-{mode}" style="background:{p.page};color:{p.text};padding:32px;'
            f'flex:1;min-width:320px;box-sizing:border-box">{"".join(parts)}</section>')


html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>designkit preview</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&display=swap">
<style>body{{margin:0}}{stylesheet("light", ".mode-light")}{stylesheet("dark", ".mode-dark")}</style>
</head><body><div style="display:flex;flex-wrap:wrap">{panel("light")}{panel("dark")}</div></body></html>"""

out = Path(__file__).resolve().parent.parent / "preview.html"
out.write_text(html, encoding="utf-8")
print(out)
