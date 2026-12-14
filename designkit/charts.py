"""Chart helpers. Rules in DESIGN.md § Charts.

- Colour follows the entity, never its rank: build the mapping once from a
  stable list (e.g. all tickers, sorted) and reuse it on every chart and filter.
- Eight series at most; the rest fold into "Other".
- One y-axis per chart. Two units -> two charts.
"""

from __future__ import annotations

from .tokens import CATEGORICAL, CHART_DOWN, CHART_UP, OTHER_COLOR, PALETTES, Mode

MAX_SERIES = 8


def entity_colors(names: list[str], mode: Mode = "light", other: str = "Other") -> dict[str, str]:
    """Stable name -> colour map. Pass the FULL, stable list (not the filtered one).

    With more than 8 names, the first 7 keep slots and the rest map to the grey 'Other'.
    """
    seen: list[str] = list(dict.fromkeys(names))
    pal = CATEGORICAL[mode]
    if len(seen) <= MAX_SERIES:
        return {n: pal[i] for i, n in enumerate(seen)}
    out = {n: pal[i] for i, n in enumerate(seen[: MAX_SERIES - 1])}
    out.update({n: OTHER_COLOR[mode] for n in seen[MAX_SERIES - 1:]})
    out[other] = OTHER_COLOR[mode]
    return out


def fold_other(names: list[str], keep: list[str], other: str = "Other") -> list[str]:
    """Map every name outside `keep` to 'Other' (use on the data column before charting)."""
    k = set(keep)
    return [n if n in k else other for n in names]


def altair_scale(mapping: dict[str, str]):
    """alt.Scale for color=alt.Color('name:N', scale=altair_scale(m))."""
    import altair as alt
    return alt.Scale(domain=list(mapping), range=list(mapping.values()))


def up_down(mode: Mode = "light") -> tuple[str, str]:
    """Fill colours for gains and losses in charts (bars, candles)."""
    return CHART_UP[mode], CHART_DOWN[mode]


def altair_config(mode: Mode = "light") -> dict:
    """Theme for Altair charts shown outside Streamlit (exports, notebooks).

    Inside Streamlit, keep the default theme="streamlit": it already uses config.toml.
    """
    p = PALETTES[mode]
    return {
        "config": {
            "background": p.surface,
            "font": "IBM Plex Sans Thai, system-ui, sans-serif",
            "view": {"stroke": None},
            "range": {"category": CATEGORICAL[mode]},
            "axis": {"labelColor": p.text_muted, "titleColor": p.text_muted, "gridColor": p.grid,
                     "domainColor": p.axis, "tickColor": p.axis, "labelFontSize": 12,
                     "titleFontSize": 12, "titleFontWeight": 500},
            "legend": {"orient": "top", "labelColor": p.text, "titleColor": p.text_muted,
                       "labelFontSize": 12, "symbolType": "circle"},
            "title": {"color": p.text, "fontSize": 16, "fontWeight": 600, "anchor": "start",
                      "subtitleColor": p.text_muted},
            "line": {"strokeWidth": 2},
            "bar": {"cornerRadiusTopLeft": 4, "cornerRadiusTopRight": 4},
            "point": {"size": 64, "filled": True},
        }
    }


def plotly_template(mode: Mode = "light"):
    """plotly.graph_objects.layout.Template with the kit's colours (Plotly is optional)."""
    import plotly.graph_objects as go
    p = PALETTES[mode]
    axis = dict(gridcolor=p.grid, linecolor=p.axis, zerolinecolor=p.axis,
                tickfont=dict(color=p.text_muted, size=12), title=dict(font=dict(color=p.text_muted, size=12)))
    return go.layout.Template(layout=go.Layout(
        colorway=CATEGORICAL[mode], paper_bgcolor=p.surface, plot_bgcolor=p.surface,
        font=dict(family="IBM Plex Sans Thai, system-ui, sans-serif", color=p.text, size=13),
        xaxis=axis, yaxis=axis, hovermode="x unified",
        legend=dict(orientation="h", y=1.08, x=0, font=dict(size=12)),
        margin=dict(l=8, r=8, t=48, b=8),
    ))
