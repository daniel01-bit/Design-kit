from datetime import datetime, timedelta, timezone

import pytest

from designkit import charts, components as c, fmt
from designkit.components import KPI


def test_all_text_is_escaped():
    evil = '<script>alert("x")</script>'
    for html in (c.badge(evil), c.page_header(evil, evil, evil), c.kpi(KPI(evil, evil, None, evil)),
                 c.section(evil, evil), c.callout(evil, evil), c.empty_state(evil, evil),
                 c.error_state(evil, evil), c.source_note(evil)):
        assert "<script>" not in html
        assert "&lt;script&gt;" in html


def test_html_is_single_line_without_indentation():
    # Streamlit markdown would render indented lines as code blocks
    html = c.page_header("T", "S", statuses=[c.Status("Updated", "good")])
    assert "\n" not in html and not html.startswith(" ")


def test_badge_always_has_icon_and_rejects_unknown_tone():
    assert 'class="dk-ic"' in c.badge("Passed", "good")
    with pytest.raises(ValueError):
        c.badge("x", "green")


def test_kpi_shows_delta_tone():
    html = c.kpi(KPI("Return", "5.2%", fmt.delta(-0.01), "vs SPY"))
    assert "dk-critical" in html and "▼ -1.0%" in html and "vs SPY" in html


def test_freshness():
    now = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
    assert c.freshness(now - timedelta(hours=2), now=now).tone == "good"
    s = c.freshness(now - timedelta(days=3), now=now)
    assert s.tone == "warning" and s.text.startswith("Stale")
    assert c.freshness(None).tone == "warning"


def test_entity_colors_are_stable_and_cap_at_eight():
    names = [f"T{i}" for i in range(10)]
    m = charts.entity_colors(names)
    assert m["T0"] == charts.entity_colors(names[:3])["T0"]  # filtering does not repaint
    assert len(set(m[n] for n in names[:7])) == 7
    assert m["T7"] == m["T9"] == m["Other"]
    assert charts.entity_colors(["A", "A", "B"]) == {"A": m["T0"], "B": m["T1"]}
