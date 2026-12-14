"""CSS for the HTML components, generated from tokens so colours never drift."""

from __future__ import annotations

from .tokens import FONT_SIZE, FONT_STACK, PALETTES, RADIUS, SPACE, Mode


def css_vars(mode: Mode = "light") -> str:
    p = PALETTES[mode]
    lines = [
        f"--dk-page:{p.page}", f"--dk-surface:{p.surface}", f"--dk-surface-alt:{p.surface_alt}",
        f"--dk-border:{p.border}", f"--dk-text:{p.text}", f"--dk-muted:{p.text_muted}",
        f"--dk-primary:{p.primary}", f"--dk-link:{p.link}", f"--dk-up:{p.up}", f"--dk-down:{p.down}",
    ]
    for name, t in p.tones.items():
        lines += [f"--dk-{name}:{t.text}", f"--dk-{name}-bg:{t.bg}", f"--dk-{name}-border:{t.border}"]
    return ";".join(lines)


def stylesheet(mode: Mode = "light", scope: str = ":root") -> str:
    s, r, f = SPACE, RADIUS, FONT_SIZE
    tone_rules = "".join(
        f".dk-tone-{t}{{color:var(--dk-{t});background:var(--dk-{t}-bg);border-color:var(--dk-{t}-border)}}"
        for t in ("good", "warning", "critical", "info", "neutral")
    )
    return f"""
{scope}{{{css_vars(mode)}}}
.dk{{font-family:{FONT_STACK};color:var(--dk-text);line-height:1.5}}
.dk *{{box-sizing:border-box}}
.dk-header{{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:{s['md']}px;padding-bottom:{s['lg']}px;margin-bottom:{s['xl']}px;border-bottom:1px solid var(--dk-border)}}
.dk-eyebrow{{font-size:{f['caption']}px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--dk-primary);margin:0 0 {s['xs']}px}}
.dk-title{{font-size:{f['h1']}px;font-weight:700;line-height:1.2;margin:0;letter-spacing:-.01em}}
.dk-subtitle{{font-size:{f['body']}px;color:var(--dk-muted);margin:{s['xs']}px 0 0;max-width:70ch}}
.dk-meta{{display:flex;flex-wrap:wrap;gap:{s['sm']}px;align-items:center}}
.dk-badge{{display:inline-flex;align-items:center;gap:6px;font-size:{f['caption'] + 1}px;font-weight:600;line-height:1;padding:5px 10px;border:1px solid;border-radius:{r['pill']}px;white-space:nowrap}}
.dk-badge .dk-ic{{display:inline-grid;place-items:center;width:15px;height:15px;border-radius:50%;background:currentColor;font-size:10px;font-weight:700}}
.dk-badge .dk-ic span{{color:var(--dk-surface)}}
{tone_rules}
.dk-kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:{s['lg']}px;margin:0 0 {s['xl']}px}}
.dk-kpi{{background:var(--dk-surface);border:1px solid var(--dk-border);border-radius:{r['md']}px;padding:{s['lg']}px {s['lg']}px {s['md']}px;min-width:0}}
.dk-kpi-label{{font-size:{f['small']}px;font-weight:500;color:var(--dk-muted);margin:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.dk-kpi-value{{font-size:{f['kpi']}px;font-weight:650;line-height:1.15;margin:{s['xs']}px 0 {s['sm']}px;letter-spacing:-.01em;overflow-wrap:anywhere}}
.dk-kpi-row{{display:flex;flex-wrap:wrap;align-items:center;gap:{s['sm']}px;font-size:{f['caption'] + 1}px;color:var(--dk-muted)}}
.dk-delta{{font-weight:650;font-variant-numeric:tabular-nums}}
.dk-delta.dk-good{{color:var(--dk-up)}}.dk-delta.dk-critical{{color:var(--dk-down)}}.dk-delta.dk-neutral{{color:var(--dk-muted)}}
@media (max-width:480px){{.dk-kpis{{grid-template-columns:repeat(2,minmax(0,1fr));gap:{s['md']}px}}.dk-kpi{{padding:{s['md']}px}}.dk-kpi-value{{font-size:22px}}.dk-title{{font-size:{f['h2']}px}}}}
.dk-section{{margin:{s['2xl']}px 0 {s['md']}px}}
.dk-section h3{{font-size:{f['h3']}px;font-weight:650;margin:0;line-height:1.3}}
.dk-section p{{font-size:{f['small']}px;color:var(--dk-muted);margin:2px 0 0}}
.dk-callout{{display:flex;gap:{s['md']}px;align-items:flex-start;border:1px solid;border-left-width:4px;border-radius:{r['md']}px;padding:{s['md']}px {s['lg']}px;margin:{s['sm']}px 0 {s['lg']}px}}
.dk-callout .dk-ic{{flex:none;display:grid;place-items:center;width:22px;height:22px;border-radius:50%;background:currentColor;font-size:13px;font-weight:700;margin-top:1px}}
.dk-callout .dk-ic span{{color:var(--dk-surface)}}
.dk-callout-title{{font-weight:650;margin:0;font-size:{f['body']}px}}
.dk-callout-body{{color:var(--dk-text);margin:2px 0 0;font-size:{f['small']}px}}
.dk-empty{{text-align:center;padding:{s['3xl']}px {s['xl']}px;border:1px dashed var(--dk-border);border-radius:{r['md']}px;background:var(--dk-surface);margin:{s['sm']}px 0 {s['lg']}px}}
.dk-empty-title{{font-weight:650;margin:0 0 {s['xs']}px;font-size:{f['body']}px}}
.dk-empty-hint{{color:var(--dk-muted);margin:0;font-size:{f['small']}px}}
.dk-note{{font-size:{f['caption']}px;color:var(--dk-muted);margin:{s['xs']}px 0 {s['lg']}px}}
.dk-note b{{font-weight:600;color:var(--dk-text)}}
""".strip()


def streamlit_overrides() -> str:
    """Small, safe tweaks on top of the Streamlit theme. Keep this list short."""
    return """
.block-container{padding-top:2rem;max-width:1280px}
[data-testid="stMetricValue"]{font-variant-numeric:tabular-nums}
[data-testid="stDataFrame"] {font-variant-numeric:tabular-nums}
#MainMenu{visibility:hidden}footer{visibility:hidden}
""".strip()
