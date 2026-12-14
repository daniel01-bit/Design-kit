# designkit

One look for every Streamlit dashboard: design rules, a light + dark theme,
ready-made components (header, KPI cards, badges, empty/error states), number
formatting, and chart/table helpers.

- **Rules:** [DESIGN.md](DESIGN.md)
- **For AI assistants:** [CLAUDE.md](CLAUDE.md)
- **See everything:** `streamlit run examples/demo_app.py`, or `python scripts/preview.py` and open `preview.html`

## Use it in a project

**New project:** click **Use this template** on GitHub (set this repo as a
template in *Settings → Template repository*).

**Existing project:**

```bash
pip install "git+https://github.com/daniel01-bit/design-kit.git"
cp -r path/to/design-kit/.streamlit .          # theme (colours, font, charts)
cp path/to/design-kit/CLAUDE.md .              # or merge into the project's CLAUDE.md
```

```python
from designkit import fmt, page
from designkit.page import KPI

page.setup("Trading Sim")
page.header("Today", "Signals and paper portfolio", statuses=[page.freshness(last_run)])
page.kpis([
    KPI("Portfolio value", fmt.money(value), fmt.delta(day_return), "today"),
    KPI("Return vs SPY", fmt.pct(excess, signed=True), None, "30 days"),
])
if df.empty:
    page.empty("No signals today", "The market was closed.")
```

## What is inside

| Module | Needs Streamlit | What |
| --- | --- | --- |
| `designkit/tokens.py` | no | Colours, type, spacing. The only place values live |
| `designkit/fmt.py` | no | `num`, `pct`, `money`, `compact`, `delta`, `when`, `ago` |
| `designkit/components.py` | no | HTML for header, KPI, badge, callout, empty, error, source note |
| `designkit/charts.py` | no | Stable series colours, Altair scale, Plotly template |
| `designkit/tables.py` | no | Formatted, signed-coloured `st.dataframe` input |
| `designkit/page.py` | yes | `setup`, `header`, `kpis`, `section`, `chart`, `empty`, `error`, … |
| `.streamlit/config.toml` | | Light and dark theme, chart colours |

## Changing the look

Edit `designkit/tokens.py` **and** `.streamlit/config.toml`, then run
`pytest`. The tests fail if the two disagree or if a text colour drops below
WCAG AA contrast. Bump the version in `pyproject.toml`.

Notes
- The `[theme.light]` / `[theme.dark]` sections need a recent Streamlit.
- If the IBM Plex Sans Thai font does not load, delete the `font =` line in
  `config.toml`; the system font is used instead.

---

## สรุปภาษาไทย

ชุดนี้ทำให้ทุก dashboard หน้าตาเหมือนกันและดูเป็นงานชุดเดียว
- กติกาอยู่ใน `DESIGN.md` ส่วนค่าสี ขนาดตัวอักษร และระยะห่างอยู่ที่ `designkit/tokens.py` ที่เดียว
- หน้าใหม่ให้ประกอบจาก `designkit.page` และจัดรูปตัวเลขด้วย `designkit.fmt` เสมอ ห้ามพิมพ์รหัสสีเองในโปรเจกต์
- รันเทสต์ทุกครั้งที่แก้ธีม เทสต์จะเช็กให้ว่า config.toml ตรงกับ tokens และสีตัวอักษรอ่านง่ายพอ
