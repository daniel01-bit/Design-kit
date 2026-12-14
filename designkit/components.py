"""HTML for each building block, as plain strings.

These functions have no Streamlit dependency, so they are easy to test and to
preview. designkit.page wraps them for Streamlit. Every argument that can carry
user or data text is HTML-escaped.

Output is one line with no leading indentation: Streamlit's markdown would turn
indented lines into code blocks.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from html import escape

from . import fmt
from .fmt import Delta
from .tokens import TONE_ICONS

TONES = ("good", "warning", "critical", "info", "neutral")


def _e(x: object) -> str:
    return escape(str(x), quote=True)


def _tone(tone: str) -> str:
    if tone not in TONES:
        raise ValueError(f"tone must be one of {TONES}, got {tone!r}")
    return tone


def _icon(tone: str) -> str:
    return f'<span class="dk-ic" aria-hidden="true"><span>{TONE_ICONS[tone]}</span></span>'


def badge(text: str, tone: str = "neutral") -> str:
    """Pill with icon + word. Status never relies on colour alone."""
    t = _tone(tone)
    return f'<span class="dk-badge dk-tone-{t}">{_icon(t)}{_e(text)}</span>'


@dataclass(frozen=True)
class Status:
    text: str
    tone: str = "neutral"


def freshness(updated: datetime | str | None, stale_after: timedelta = timedelta(hours=26),
              now: datetime | None = None) -> Status:
    """'Updated 3 h ago' (good) or 'Stale: updated 2 days ago' (warning)."""
    if updated is None or fmt.is_missing(updated):
        return Status("No update time", "warning")
    now = now or datetime.now(timezone.utc)
    ts = fmt.aware(updated)
    rel = fmt.ago(ts, now)
    if fmt.aware(now) - ts > stale_after:
        return Status(f"Stale: updated {rel}", "warning")
    return Status(f"Updated {rel}", "good")


def page_header(title: str, subtitle: str | None = None, eyebrow: str | None = None,
                statuses: list[Status] | None = None) -> str:
    left = ""
    if eyebrow:
        left += f'<p class="dk-eyebrow">{_e(eyebrow)}</p>'
    left += f'<h1 class="dk-title">{_e(title)}</h1>'
    if subtitle:
        left += f'<p class="dk-subtitle">{_e(subtitle)}</p>'
    right = "".join(badge(s.text, s.tone) for s in (statuses or []))
    meta = f'<div class="dk-meta">{right}</div>' if right else ""
    return f'<div class="dk dk-header"><div>{left}</div>{meta}</div>'


@dataclass(frozen=True)
class KPI:
    label: str
    value: str                 # already formatted, e.g. fmt.money(x)
    delta: Delta | None = None
    note: str | None = None    # e.g. "vs SPY, 30 days"


def kpi(item: KPI) -> str:
    row = ""
    if item.delta is not None:
        tone = item.delta.tone if item.delta.tone in ("good", "critical") else "neutral"
        row += f'<span class="dk-delta dk-{tone}">{_e(item.delta.text)}</span>'
    if item.note:
        row += f"<span>{_e(item.note)}</span>"
    row_html = f'<div class="dk-kpi-row">{row}</div>' if row else ""
    return (f'<div class="dk-kpi"><p class="dk-kpi-label" title="{_e(item.label)}">{_e(item.label)}</p>'
            f'<p class="dk-kpi-value">{_e(item.value)}</p>{row_html}</div>')


def kpi_grid(items: list[KPI]) -> str:
    """3-5 headline numbers. More than 5 means the page has no headline."""
    return f'<div class="dk dk-kpis">{"".join(kpi(i) for i in items)}</div>'


def section(title: str, caption: str | None = None) -> str:
    cap = f"<p>{_e(caption)}</p>" if caption else ""
    return f'<div class="dk dk-section"><h3>{_e(title)}</h3>{cap}</div>'


def callout(title: str, body: str | None = None, tone: str = "info") -> str:
    t = _tone(tone)
    b = f'<p class="dk-callout-body">{_e(body)}</p>' if body else ""
    role = ' role="alert"' if t == "critical" else ""
    return (f'<div class="dk dk-callout dk-tone-{t}"{role}>{_icon(t)}'
            f'<div><p class="dk-callout-title">{_e(title)}</p>{b}</div></div>')


def empty_state(title: str = "No data yet", hint: str | None = None) -> str:
    h = f'<p class="dk-empty-hint">{_e(hint)}</p>' if hint else ""
    return f'<div class="dk dk-empty"><p class="dk-empty-title">{_e(title)}</p>{h}</div>'


def error_state(title: str = "Could not load data", detail: str | None = None,
                next_step: str | None = "Try again in a few minutes.") -> str:
    """Say what failed and what to do next. Never show a raw traceback."""
    body = " ".join(x for x in (detail, next_step) if x)
    return callout(title, body or None, tone="critical")


def source_note(source: str, updated: datetime | str | None = None) -> str:
    """'Source: Yahoo Finance · Updated 13 Dec 2026, 09:30 (+07)' under every chart/table."""
    up = f" · Updated {_e(fmt.when(updated))}" if updated is not None else ""
    return f'<p class="dk dk-note"><b>Source:</b> {_e(source)}{up}</p>'
