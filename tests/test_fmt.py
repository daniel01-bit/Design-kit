from datetime import datetime, timedelta, timezone

import pytest

from designkit import fmt


@pytest.mark.parametrize("x,expected", [(None, "—"), (float("nan"), "—"), (1234567.8, "1,234,568")])
def test_num(x, expected):
    assert fmt.num(x) == expected


def test_pct_takes_fractions_and_never_shows_negative_zero():
    assert fmt.pct(0.052) == "5.2%"
    assert fmt.pct(-0.0004) == "0.0%"
    assert fmt.pct(0.012, signed=True) == "+1.2%"
    assert fmt.pct(-0.012, signed=True) == "-1.2%"


def test_money():
    assert fmt.money(1234.5) == "฿1,234.50"
    assert fmt.money(-12, "USD") == "-$12.00"
    assert fmt.money(-0.001) == "฿0.00"
    assert fmt.money(1_250_000, short=True) == "฿1.2M" or fmt.money(1_250_000, short=True) == "฿1.3M"


def test_compact():
    assert fmt.compact(1_250_000) in ("1.2M", "1.3M")
    assert fmt.compact(999) == "999"
    assert fmt.compact(None) == "—"


def test_delta_arrow_sign_and_tone():
    d = fmt.delta(0.012)
    assert d.text == "▲ +1.2%" and d.tone == "good"
    d = fmt.delta(-0.012)
    assert d.text == "▼ -1.2%" and d.tone == "critical"
    # lower is better
    assert fmt.delta(-0.012, good_when="down").tone == "good"
    # no judgement
    assert fmt.delta(0.5, kind="num", good_when=None).tone == "neutral"
    # rounds to zero -> neutral, no arrow
    d = fmt.delta(0.00001)
    assert d.tone == "neutral" and "▲" not in d.text
    assert fmt.delta(None).text == "—"
    assert fmt.delta(0.004, kind="pp").text == "▲ +0.4 pp"
    assert fmt.delta(-250, kind="money", currency="USD").text == "▼ -$250.00"


def test_when_uses_bangkok_time_and_treats_naive_as_utc():
    assert fmt.when(datetime(2026, 12, 13, 2, 30)) == "13 Dec 2026, 09:30 (+07)"
    assert fmt.when("2026-12-13T02:30:00+00:00") == "13 Dec 2026, 09:30 (+07)"


def test_ago():
    now = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
    assert fmt.ago(now - timedelta(seconds=10), now) == "just now"
    assert fmt.ago(now - timedelta(minutes=5), now) == "5 min ago"
    assert fmt.ago(now - timedelta(hours=3), now) == "3 h ago"
    assert fmt.ago(now - timedelta(days=1), now) == "1 day ago"
    assert fmt.ago(now - timedelta(days=2), now) == "2 days ago"
