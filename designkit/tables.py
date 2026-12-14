"""Table helpers: consistent number formats and signed colouring.

    st.dataframe(tables.styled(df, pct=["return"], money=["value"], signed=["return"]),
                 hide_index=True)
"""

from __future__ import annotations

from . import fmt
from .tokens import PALETTES, Mode


def styled(df, pct: list[str] = (), money: list[str] = (), num: list[str] = (),
           signed: list[str] = (), good_when: str = "up", currency: str = "THB",
           digits: int = 1, mode: Mode = "light"):
    """Return a pandas Styler: formatted numbers, up/down text colour on `signed` columns.

    Colour is a second cue only; the sign (+/-) stays in the text.
    """
    p = PALETTES[mode]
    fmts = {}
    fmts.update({c: (lambda v, d=digits: fmt.pct(v, d, signed=True)) if c in signed
                 else (lambda v, d=digits: fmt.pct(v, d)) for c in pct})
    fmts.update({c: (lambda v: fmt.money(v, currency)) for c in money})
    fmts.update({c: (lambda v, d=digits: fmt.num(v, d)) for c in num})

    def color(v):
        if fmt.is_missing(v) or v == 0:
            return ""
        good = (v > 0) == (good_when == "up")
        return f"color: {p.up if good else p.down}"

    sty = df.style.format(fmts, na_rep=fmt.DASH)
    cols = [c for c in signed if c in df.columns]
    if cols:
        sty = sty.map(color, subset=cols)
    return sty
