"""config.toml and tokens.py must agree, or charts and components drift apart."""

import tomllib
from pathlib import Path

import pytest

from designkit import tokens

CONFIG = tomllib.loads((Path(__file__).parent.parent / ".streamlit" / "config.toml").read_text("utf-8"))


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_theme_matches_tokens(mode):
    t = CONFIG["theme"][mode]
    p = tokens.PALETTES[mode]
    assert t["primaryColor"] == p.primary
    assert t["backgroundColor"] == p.page
    assert t["secondaryBackgroundColor"] == p.surface
    assert t["textColor"] == p.text
    assert t["borderColor"] == p.border
    assert t["linkColor"] == p.link
    assert t["greenTextColor"] == p.up
    assert t["redTextColor"] == p.down
    assert t["chartCategoricalColors"] == tokens.CATEGORICAL[mode]
    assert t["chartSequentialColors"] == tokens.SEQUENTIAL
    assert len(t["chartSequentialColors"]) == 10
    assert t["sidebar"]["backgroundColor"] == p.surface


def _lum(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_text_colours_pass_wcag_aa(mode):
    p = tokens.PALETTES[mode]
    for ink in (p.text, p.text_muted, p.up, p.down, p.link):
        for bg in (p.page, p.surface):
            assert contrast(ink, bg) >= 4.5, (mode, ink, bg)
    for name, tone in p.tones.items():
        assert contrast(tone.text, tone.bg) >= 4.5, (mode, name)
    assert contrast("#ffffff", p.primary) >= 4.5  # white text on primary button
