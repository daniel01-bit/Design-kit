"""Number, money, change and time formatting. One place, so every page reads the same.

Rules (see DESIGN.md): missing values show an em dash, percentages take fractions
(0.052 -> "5.2%"), changes always carry an arrow AND a sign so meaning never
depends on colour.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from zoneinfo import ZoneInfo

DASH = "—"
DEFAULT_TZ = "Asia/Bangkok"
CURRENCY_SYMBOLS = {"THB": "฿", "USD": "$", "EUR": "€", "JPY": "¥"}

GoodWhen = Literal["up", "down", None]
Kind = Literal["pct", "num", "money", "pp"]


def is_missing(x: object) -> bool:
    if x is None:
        return True
    try:
        return bool(math.isnan(x))  # type: ignore[arg-type]
    except TypeError:
        pass
    try:  # pandas NA / NaT without importing pandas
        import pandas as pd
        return bool(pd.isna(x))
    except (ImportError, TypeError, ValueError):
        return False


def num(x: float | int | None, digits: int = 0) -> str:
    """1234567.8 -> '1,234,568' (digits=0)."""
    if is_missing(x):
        return DASH
    return f"{float(x):,.{digits}f}"


def compact(x: float | int | None, digits: int = 1) -> str:
    """1_250_000 -> '1.3M'. For KPI tiles and axis labels, not tables."""
    if is_missing(x):
        return DASH
    v = float(x)
    for limit, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(v) >= limit:
            return f"{v / limit:,.{digits}f}{suffix}"
    return f"{v:,.{digits if v % 1 else 0}f}"


def pct(x: float | None, digits: int = 1, signed: bool = False) -> str:
    """Fraction in, percent out: 0.052 -> '5.2%'."""
    if is_missing(x):
        return DASH
    v = round(float(x) * 100, digits)
    if v == 0:
        v = 0.0  # no "-0.0%"
    sign = "+" if signed and v > 0 else ""
    return f"{sign}{v:,.{digits}f}%"


def money(x: float | None, currency: str = "THB", digits: int = 2, short: bool = False) -> str:
    """-1234.5 -> '-฿1,234.50'. short=True -> '฿1.2M'."""
    if is_missing(x):
        return DASH
    v = float(x)
    sym = CURRENCY_SYMBOLS.get(currency, currency + " ")
    body = compact(abs(v), 1) if short else f"{abs(v):,.{digits}f}"
    return f"{'-' if v < 0 and body.strip('0.,') else ''}{sym}{body}"


@dataclass(frozen=True)
class Delta:
    """A formatted change: text such as '▲ +1.2%' and a tone for colour."""
    text: str
    tone: str  # "good" | "critical" | "neutral"


def delta(x: float | None, kind: Kind = "pct", digits: int | None = None,
          good_when: GoodWhen = "up", currency: str = "THB") -> Delta:
    """Format a change with arrow + sign, and decide if it is good or bad.

    kind: "pct" (fraction in), "pp" (percentage points, fraction in), "num", "money".
    digits: default 1 for pct/pp, 0 for num, 2 for money.
    good_when: "up" (returns), "down" (drawdown, cost), None (no judgement).
    """
    if digits is None:
        digits = {"pct": 1, "pp": 1, "num": 0, "money": 2}[kind]
    if is_missing(x):
        return Delta(DASH, "neutral")
    v = float(x)
    scaled = v * 100 if kind in ("pct", "pp") else v
    if round(scaled, digits) == 0:
        zero = {"pct": pct(0, digits), "pp": f"{0:.{digits}f} pp",
                "num": num(0, digits), "money": money(0, currency, digits)}[kind]
        return Delta(f"– {zero}", "neutral")
    arrow, sign = ("▲", "+") if v > 0 else ("▼", "-")
    mag = abs(v)
    body = {"pct": pct(mag, digits), "pp": f"{mag * 100:,.{digits}f} pp",
            "num": num(mag, digits), "money": money(mag, currency, digits)}[kind]
    if good_when is None:
        tone = "neutral"
    else:
        tone = "good" if (v > 0) == (good_when == "up") else "critical"
    return Delta(f"{arrow} {sign}{body}", tone)


def aware(ts: datetime | str) -> datetime:
    if isinstance(ts, str):
        ts = datetime.fromisoformat(ts)
    return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)


def when(ts: datetime | str | None, tz: str = DEFAULT_TZ) -> str:
    """'13 Dec 2026, 09:30 (+07)'. Naive datetimes are treated as UTC."""
    if ts is None or is_missing(ts):
        return DASH
    local = aware(ts).astimezone(ZoneInfo(tz))
    off = local.strftime("%z")
    return f"{local.day} {local:%b %Y, %H:%M} ({off[:3]})"


def ago(ts: datetime | str | None, now: datetime | None = None) -> str:
    """'just now', '5 min ago', '3 h ago', '2 days ago'."""
    if ts is None or is_missing(ts):
        return DASH
    now = now or datetime.now(timezone.utc)
    secs = (aware(now) - aware(ts)).total_seconds()
    if secs < 60:
        return "just now"
    if secs < 3600:
        return f"{int(secs // 60)} min ago"
    if secs < 86400:
        return f"{int(secs // 3600)} h ago"
    days = int(secs // 86400)
    return f"{days} day{'s' if days != 1 else ''} ago"
