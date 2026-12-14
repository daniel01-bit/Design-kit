# Instructions for AI coding assistants

This project uses **designkit** for every Streamlit page.

Before writing or changing any UI:
1. Read `DESIGN.md` (rules) and follow it. Where this project has its own
   `DESIGN.md` exceptions section, those win.
2. Build pages from `designkit.page` (header, kpis, section, chart, empty, error,
   source, badge) and format every number with `designkit.fmt`.
3. Never write hex colours, font sizes, pixel spacing or custom CSS in the app.
   If something is missing, add it to `designkit/` (tokens, css, components)
   and its tests, not to the page.
4. Every data block needs loading, empty, error and stale states (DESIGN.md § 9).
5. Charts: one y-axis, colours from `charts.entity_colors()` built on the full
   stable list of names, no pie/donut, title states the takeaway.
6. Escape any text that came from data or users. `designkit.components` already
   does; do not pass raw HTML through `st.markdown(..., unsafe_allow_html=True)`.
7. When done, check the page against DESIGN.md § 13 "Definition of done" and
   say which items you verified and how.
