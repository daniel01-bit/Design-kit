"""Design tokens: the single source of truth for colour, type and spacing.

Every other file (CSS, charts, .streamlit/config.toml) reads from here.
tests/test_config_sync.py fails if config.toml drifts from these values.

Colour notes
- Categorical and sequential colours are a validated default data-viz palette:
  adjacent pairs pass colour-blind separation checks in both modes. Keep the
  slot ORDER; it is part of what makes the palette safe.
- Text colours meet WCAG AA (>= 4.5:1) on their surface. Status colours always
  ship with an icon and a word, never colour alone.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Mode = Literal["light", "dark"]
Tone = Literal["good", "warning", "critical", "info", "neutral"]


@dataclass(frozen=True)
class ToneColors:
    text: str
    bg: str
    border: str


@dataclass(frozen=True)
class Palette:
    # surfaces
    page: str            # app background
    surface: str         # cards, sidebar
    surface_alt: str     # table header, subtle fills
    border: str          # hairlines around cards and inputs
    # ink
    text: str
    text_muted: str      # captions, axis labels, units
    # brand
    primary: str         # buttons, focus, selected state
    link: str
    # money direction (text-safe)
    up: str
    down: str
    # chart chrome
    grid: str
    axis: str
    # tones for badges and callouts
    tones: dict[str, ToneColors]


LIGHT = Palette(
    page="#f9f9f9",
    surface="#ffffff",
    surface_alt="#f3f3f4",
    border="#e3e3e3",
    text="#191919",
    text_muted="#666666",
    primary="#2370cd",
    link="#1b64be",
    up="#006c10",
    down="#b3261e",
    grid="#e7e7e7",
    axis="#c2c2c2",
    tones={
        "good": ToneColors(text="#006c10", bg="#e8f5ea", border="#b9dfbf"),
        "warning": ToneColors(text="#8a5a00", bg="#fff5dc", border="#f3d48a"),
        "critical": ToneColors(text="#b3261e", bg="#fdecec", border="#f3b9b6"),
        "info": ToneColors(text="#1b64be", bg="#eaf2fc", border="#b6d5f8"),
        "neutral": ToneColors(text="#444444", bg="#f1f1f2", border="#dcdcdc"),
    },
)

DARK = Palette(
    page="#0b0b0b",
    surface="#191919",
    surface_alt="#222222",
    border="#303030",
    text="#efefef",
    text_muted="#9c9c9c",
    primary="#2370cd",
    link="#519ced",
    up="#53c556",
    down="#f07a7a",
    grid="#303030",
    axis="#474747",
    tones={
        "good": ToneColors(text="#53c556", bg="#14301a", border="#25542d"),
        "warning": ToneColors(text="#fbb315", bg="#352a0f", border="#5c4815"),
        "critical": ToneColors(text="#f07a7a", bg="#3a1a1a", border="#632a2a"),
        "info": ToneColors(text="#6aabf1", bg="#13263d", border="#1f4470"),
        "neutral": ToneColors(text="#c8c8c8", bg="#262626", border="#3a3a3a"),
    },
)

PALETTES: dict[str, Palette] = {"light": LIGHT, "dark": DARK}

# Categorical series colours, fixed order. Never cycle: series 9+ fold into "Other".
CATEGORICAL: dict[str, list[str]] = {
    "light": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
    "dark": ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"],
}
OTHER_COLOR = {"light": "#a3a3a3", "dark": "#6b6b6b"}

# One-hue sequential ramp (blue), light -> dark, 10 steps (Streamlit wants exactly 10).
SEQUENTIAL = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1",
              "#519ced", "#257de0", "#1b64be", "#0f4a96", "#0e3d7e"]

# Price-direction marks in charts (fills, not text).
CHART_UP = {"light": "#008a17", "dark": "#0aac23"}
CHART_DOWN = {"light": "#ec4647", "dark": "#eb6263"}

# Status palette for state (never reused as a series colour).
STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d"}

TONE_ICONS: dict[str, str] = {"good": "✓", "warning": "!", "critical": "✕", "info": "i", "neutral": "•"}

# Type: one sans family for everything. IBM Plex Sans Thai covers Thai and Latin.
FONT_STACK = ('"IBM Plex Sans Thai", "Noto Sans Thai", system-ui, -apple-system, '
              '"Segoe UI", Roboto, sans-serif')
FONT_SIZE = {"caption": 12, "small": 14, "body": 16, "h3": 20, "h2": 24, "h1": 30, "kpi": 28}
FONT_WEIGHT = {"regular": 400, "medium": 500, "semibold": 600, "bold": 700}

# Spacing: multiples of 4, prefer multiples of 8.
SPACE = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "2xl": 32, "3xl": 48}
RADIUS = {"sm": 6, "md": 10, "pill": 999}
