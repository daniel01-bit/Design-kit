"""Streamlit layer: thin wrappers that render designkit.components.

Typical page:

    from designkit import page, fmt
    page.setup("Trading Sim", subtitle="Daily signals vs SPY")
    page.header("Today", statuses=[page.freshness(last_run)])
    page.kpis([KPI("Portfolio", fmt.money(v), fmt.delta(r)), ...])
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from . import components as c
from .components import KPI, Status, freshness  # re-export for one import
from .css import streamlit_overrides, stylesheet
from .tokens import Mode

__all__ = ["setup", "mode", "header", "kpis", "section", "callout", "empty", "error",
           "source", "badge", "badges", "chart", "KPI", "Status", "freshness"]


def mode() -> Mode:
    """Current Streamlit theme ('light' or 'dark'); light if it cannot be read."""
    try:
        t = st.context.theme.type  # Streamlit >= 1.46
        return "dark" if t == "dark" else "light"
    except Exception:
        return "light"


def _html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def setup(title: str, icon: str = "📊", layout: str = "wide") -> None:
    """Call once, first thing on every page."""
    st.set_page_config(page_title=title, page_icon=icon, layout=layout)
    _html(f"<style>{stylesheet(mode())}\n{streamlit_overrides()}</style>")


def header(title: str, subtitle: str | None = None, eyebrow: str | None = None,
           statuses: list[Status] | None = None) -> None:
    _html(c.page_header(title, subtitle, eyebrow, statuses))


def kpis(items: list[KPI]) -> None:
    _html(c.kpi_grid(items))


def section(title: str, caption: str | None = None) -> None:
    _html(c.section(title, caption))


def callout(title: str, body: str | None = None, tone: str = "info") -> None:
    _html(c.callout(title, body, tone))


def empty(title: str = "No data yet", hint: str | None = None) -> None:
    _html(c.empty_state(title, hint))


def error(title: str = "Could not load data", detail: str | None = None,
          next_step: str | None = "Try again in a few minutes.") -> None:
    _html(c.error_state(title, detail, next_step))


def source(source: str, updated: datetime | str | None = None) -> None:
    _html(c.source_note(source, updated))


def badge(text: str, tone: str = "neutral") -> None:
    _html(c.badge(text, tone))


def badges(items: list[tuple[str, str]]) -> None:
    """Several badges on one line: [("Passed", "good"), ("Beta", "info")]."""
    _html('<div class="dk dk-meta">' + "".join(c.badge(t, tone) for t, tone in items) + "</div>")


def chart(fig, source_text: str | None = None, updated: datetime | str | None = None) -> None:
    """Show an Altair or Plotly chart full width, then its source line.

    Uses Streamlit's own chart theme, which reads the colours in config.toml.
    """
    mod = type(fig).__module__
    if mod.startswith("plotly"):
        _stretch(st.plotly_chart, fig)
    else:
        _stretch(st.altair_chart, fig)
    if source_text:
        source(source_text, updated)


def _stretch(fn, fig) -> None:
    try:
        fn(fig, width="stretch")           # newer Streamlit
    except TypeError:
        fn(fig, use_container_width=True)  # older Streamlit
