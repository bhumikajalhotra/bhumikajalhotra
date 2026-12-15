"""Tiny text-to-SVG-path engine.

Every label in the profile art is converted to vector outlines so the design
looks identical on every device (GitHub's image proxy blocks web fonts, and
system font fallbacks are unpredictable).
"""
from __future__ import annotations

import os
from functools import lru_cache

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

FONT_FILES = {
    "sans-medium": "SpaceGrotesk-Medium.ttf",
    "sans-semibold": "SpaceGrotesk-SemiBold.ttf",
    "sans-bold": "SpaceGrotesk-Bold.ttf",
    "serif": "InstrumentSerif-Regular.ttf",
    "serif-italic": "InstrumentSerif-Italic.ttf",
    "mono": "JetBrainsMono-Regular.ttf",
    "mono-medium": "JetBrainsMono-Medium.ttf",
    "mono-semibold": "JetBrainsMono-SemiBold.ttf",
}


def _fmt(value: float) -> str:
    value = round(value, 1)
    if value == 0:
        return "0"
    out = f"{value:.1f}".rstrip("0").rstrip(".")
    return out or "0"


@lru_cache(maxsize=None)
def _load(font_key: str):
    font = TTFont(os.path.join(FONT_DIR, FONT_FILES[font_key]))
    return (
        font.getGlyphSet(),
        font.getBestCmap(),
        font["head"].unitsPerEm,
        font["hmtx"].metrics,
    )


def text_width(font_key: str, text: str, size: float, tracking: float = 0.0) -> float:
    """Width of a single line, in SVG user units."""
    glyphs, cmap, upm, hmtx = _load(font_key)
    scale = size / upm
    width = 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is not None:
            width += hmtx[name][0] * scale
        else:
            width += size * 0.5
    width += tracking * max(len(text) - 1, 0)
    return width


def text_path(
    font_key: str,
    text: str,
    x: float,
    y: float,
    size: float,
    fill: str,
    *,
    tracking: float = 0.0,
    anchor: str = "start",
    opacity: float | None = None,
    extra: str = "",
) -> str:
    """Return an SVG <path> for a single line of text with baseline at y."""
    glyphs, cmap, upm, hmtx = _load(font_key)
    scale = size / upm
    width = text_width(font_key, text, size, tracking)

    cursor = x
    if anchor == "middle":
        cursor -= width / 2
    elif anchor == "end":
        cursor -= width

    chunks: list[str] = []
    for ch in text:
        name = cmap.get(ord(ch))
        if name is not None:
            pen = SVGPathPen(glyphs, ntos=_fmt)
            tpen = TransformPen(pen, (scale, 0, 0, -scale, cursor, y))
            glyphs[name].draw(tpen)
            d = pen.getCommands()
            if d:
                chunks.append(d)
            cursor += hmtx[name][0] * scale
        else:
            cursor += size * 0.5
        cursor += tracking

    attrs = f'fill="{fill}"'
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    if extra:
        attrs += f" {extra}"
    return f'<path d="{" ".join(chunks)}" {attrs}/>'


def fit_size(font_key: str, text: str, max_width: float, start: float, tracking: float = 0.0) -> float:
    """Largest integer font size that keeps a line inside max_width."""
    size = start
    while size > 6 and text_width(font_key, text, size, tracking) > max_width:
        size -= 0.5
    return size
