import pandas as pd

from designkit import tables, tokens


def test_styled_formats_and_colours_signed_columns():
    df = pd.DataFrame({"Ticker": ["A", "B", "C"], "Return": [0.041, -0.003, None], "Value": [1000.0, 2.5, 3.0]})
    html = tables.styled(df, pct=["Return"], money=["Value"], signed=["Return"]).to_html()
    assert "+4.1%" in html and "-0.3%" in html and "—" in html
    assert "฿1,000.00" in html
    assert tokens.LIGHT.up in html and tokens.LIGHT.down in html
