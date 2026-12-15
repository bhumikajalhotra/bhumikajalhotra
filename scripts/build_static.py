#!/usr/bin/env python3
"""Builds the hand-crafted SVG art for Bhumika's profile.

Outputs:
  assets/hero-light.svg, assets/hero-dark.svg
  assets/work-halfstep.svg, assets/work-fixtrace.svg, assets/work-impulse.svg
  assets/cta-light.svg, assets/cta-dark.svg

Usage: python3 scripts/build_static.py
Requires: fonttools (pip install fonttools)
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from typo import fit_size, text_path, text_width  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# Shared design tokens -------------------------------------------------------
ACCENT = "#6C4DFF"
CORAL = "#FF6B57"
LIME = "#C9F24D"
LIME_TEXT = "#E4FF95"
SKY = "#8FD3FF"
MINT = "#7CE8C1"
YELLOW = "#FFD166"

ACCENTS = {
    "violet": "#6C4DFF",
    "coral": "#FF6B57",
    "lime": "#C9F24D",
    "sky": "#8FD3FF",
    "mint": "#7CE8C1",
    "yellow": "#FFD166",
}


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def sparkle(cx: float, cy: float, r: float, fill: str, cls: str = "", opacity: float = 1.0) -> str:
    k = 0.16
    d = (
        f"M {cx:g} {cy - r:g} "
        f"C {cx + r * k:g} {cy - r * k:g} {cx + r * k:g} {cy - r * k:g} {cx + r:g} {cy:g} "
        f"C {cx + r * k:g} {cy + r * k:g} {cx + r * k:g} {cy + r * k:g} {cx:g} {cy + r:g} "
        f"C {cx - r * k:g} {cy + r * k:g} {cx - r * k:g} {cy + r * k:g} {cx - r:g} {cy:g} "
        f"C {cx - r * k:g} {cy - r * k:g} {cx - r * k:g} {cy - r * k:g} {cx:g} {cy - r:g} Z"
    )
    klass = f' class="{cls}"' if cls else ""
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}"{klass}/>'


def plus(cx: float, cy: float, r: float, stroke: str, opacity: float = 0.5, sw: float = 1.4) -> str:
    return (
        f'<path d="M {cx - r:g} {cy:g} H {cx + r:g} M {cx:g} {cy - r:g} V {cy + r:g}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" opacity="{opacity}"/>'
    )


def cursor_tag(x: float, y: float, color: str, label: str, outline: str, text_color: str = "#FFFFFF") -> str:
    """Figma-style multiplayer cursor with name tag, anchored at tip (0,0)."""
    tw = text_width("mono-semibold", label, 11.5)
    tag_w = tw + 18
    return (
        f'<g transform="translate({x:g} {y:g})">'
        f'<path d="M0 0 L0 18.2 L4.8 13.8 L8.3 21 L11.6 19.4 L8 12.5 L14.2 12 Z" '
        f'fill="{color}" stroke="{outline}" stroke-width="1.7" stroke-linejoin="round"/>'
        f'<rect x="14" y="14.5" width="{tag_w:.1f}" height="22" rx="6.5" fill="{color}" stroke="{outline}" stroke-width="1.4"/>'
        f'{text_path("mono-semibold", label, 14 + tag_w / 2, 29.6, 11.5, text_color, anchor="middle")}'
        f"</g>"
    )


def avatar(cx: float, cy: float, r: float, fill: str, letter: str, ring: str, letter_color: str = "#FFFFFF") -> str:
    size = r * 1.05
    return (
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}" stroke="{ring}" stroke-width="1.6"/>'
        + text_path("sans-bold", letter, cx, cy + size * 0.36, size, letter_color, anchor="middle")
    )


# ---------------------------------------------------------------------------
# HERO
# ---------------------------------------------------------------------------
def build_hero(theme: str) -> str:
    dark = theme == "dark"
    if dark:
        P = dict(
            canvas="#0B0912",
            frame="#12101B",
            ink="#F5F0E6",
            soft="#A59DB6",
            faint="#6F6782",
            line="#2A2439",
            line_strong="#3A3350",
            dot="#211C31",
            accent="#B29BFF",
            accent_solid="#7B5CFF",
            slug="#8F76FF",
            handle="#12101B",
            swatch_violet="#8B6CFF",
            swatch_ink="#F5F0E6",
            shadow_opacity=0.5,
            pill_fill="#151221",
            dim="#2A1C82",
        )
    else:
        P = dict(
            canvas="#F3EEE6",
            frame="#FBF8F2",
            ink="#16131D",
            soft="#655E73",
            faint="#938B9F",
            line="#DCD3C4",
            line_strong="#C8BEAD",
            dot="#D8CEBE",
            accent="#5A3BF0",
            accent_solid="#5A3BF0",
            slug="#5A3BF0",
            handle="#FFFFFF",
            swatch_violet="#6C4DFF",
            swatch_ink="#18151F",
            shadow_opacity=0.18,
            pill_fill="#FBF8F2",
            dim="#3A24B8",
        )
    P["card_a"] = "#5A3AF0" if not dark else "#6547F2"
    P["card_b"] = "#8A6AFF" if not dark else "#9A7BFF"

    W, H = 1200, 480
    out: list[str] = []
    a = out.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">')
    a("<title id=\"title\">Bhumika Jalhotra — bhumika.fig</title>")
    a("<desc id=\"desc\">A living design canvas: Bhumika Jalhotra, CS undergrad at PW IOI, UI/UX designer and full-stack builder. Currently building Halfstep. Open to internships and collaborations.</desc>")

    # CSS animations --------------------------------------------------------
    a("<style>")
    a("""
      .pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.55); opacity: .45; } }
      .breathe { transform-box: fill-box; transform-origin: center; animation: breathe 4.5s ease-in-out infinite; }
      @keyframes breathe { 0%,100% { transform: scale(1) rotate(0deg); opacity: .95; } 50% { transform: scale(1.12) rotate(12deg); opacity: .65; } }
      .twinkle { transform-box: fill-box; transform-origin: center; animation: twinkle 3.6s ease-in-out infinite; }
      @keyframes twinkle { 0%,100% { transform: scale(.75) rotate(0deg); opacity: .45; } 50% { transform: scale(1.15) rotate(25deg); opacity: 1; } }
      .spin { transform-box: fill-box; transform-origin: center; animation: spin 18s linear infinite; }
      @keyframes spin { to { transform: rotate(360deg); } }
      .bob { animation: bob 5.5s ease-in-out infinite; }
      @keyframes bob { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
      .cursor-a { animation: cursorA 12s cubic-bezier(.45,.05,.35,1) infinite; }
      @keyframes cursorA {
        0%   { transform: translate(602px, 436px); opacity: 0; }
        8%   { opacity: 1; }
        20%  { transform: translate(648px, 352px); }
        31%  { transform: translate(646px, 232px); }
        40%  { transform: translate(646px, 232px); }
        52%  { transform: translate(644px, 418px); }
        66%  { transform: translate(984px, 408px); }
        75%  { transform: translate(984px, 408px); }
        86%  { transform: translate(1112px, 408px); opacity: 1; }
        95%  { transform: translate(1140px, 424px); opacity: 0; }
        100% { transform: translate(1140px, 424px); opacity: 0; }
      }
      .cursor-b { animation: cursorB 5.2s cubic-bezier(.4,0,.2,1) infinite; }
      @keyframes cursorB {
        0%   { transform: translate(1188px, 404px); opacity: 0; }
        10%  { transform: translate(1164px, 398px); opacity: 1; }
        32%  { transform: translate(1124px, 356px); }
        56%  { transform: translate(1124px, 356px); }
        72%  { transform: translate(1140px, 358px); }
        86%  { transform: translate(1128px, 394px); opacity: 1; }
        100% { transform: translate(1144px, 414px); opacity: 0; }
      }
      .click-ring { transform-box: fill-box; transform-origin: center; animation: clickRing 5.2s ease-out infinite; }
      @keyframes clickRing {
        0%, 53%   { transform: scale(.2); opacity: 0; }
        56%       { transform: scale(.45); opacity: .9; }
        78%       { transform: scale(2.2); opacity: 0; }
        100%      { transform: scale(2.2); opacity: 0; }
      }
      .hl0, .hl1, .hl2, .dim12, .dim2 { animation-duration: 9s; animation-iteration-count: infinite; animation-timing-function: ease-in-out; }
      .hl0 { animation-name: hl0; } .hl1 { animation-name: hl1; } .hl2 { animation-name: hl2; }
      .dim12 { animation-name: dim12; } .dim2 { animation-name: dim2; }
      @keyframes hl0 { 0%,29% { opacity: 1; } 33%,89% { opacity: 0; } 93%,100% { opacity: 1; } }
      @keyframes hl1 { 0%,29% { opacity: 0; } 33%,57% { opacity: 1; } 61%,100% { opacity: 0; } }
      @keyframes hl2 { 0%,57% { opacity: 0; } 61%,88% { opacity: 1; } 93%,100% { opacity: 0; } }
      @keyframes dim12 { 0%,29% { opacity: 0; } 33%,89% { opacity: 1; } 93%,100% { opacity: 0; } }
      @keyframes dim2 { 0%,57% { opacity: 0; } 61%,88% { opacity: 1; } 93%,100% { opacity: 0; } }
      .float-a { animation: floatA 7s ease-in-out infinite; }
      @keyframes floatA { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
      .ring-pulse { transform-box: fill-box; transform-origin: center; animation: ringPulse 2.8s ease-out infinite; }
      @keyframes ringPulse { 0% { transform: scale(.5); opacity: .8; } 85%,100% { transform: scale(2.1); opacity: 0; } }
      @media (prefers-reduced-motion: reduce) {
        * { animation: none !important; }
        .cursor-a { transform: translate(646px, 232px); opacity: 1; }
        .cursor-b { transform: translate(1124px, 356px); opacity: 1; }
        .hl0 { opacity: 1; } .hl1, .hl2, .dim12, .dim2 { opacity: 0; }
      }
    """.strip())
    a("</style>")

    # Defs ------------------------------------------------------------------
    a("<defs>")
    a('<clipPath id="cardClip"><rect x="0.5" y="0.5" width="1199" height="479" rx="26"/></clipPath>')
    a(f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="translate(4 4)"><circle cx="1.3" cy="1.3" r="1.15" fill="{P["dot"]}"/></pattern>')
    a(f'<linearGradient id="gradNow" x1="0" y1="0" x2="360" y2="198" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{P["card_a"]}"/><stop offset="1" stop-color="{P["card_b"]}"/></linearGradient>')
    a(f'<radialGradient id="glowV" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{P["accent_solid"]}" stop-opacity="{0.22 if dark else 0.12}"/><stop offset="1" stop-color="{P["accent_solid"]}" stop-opacity="0"/></radialGradient>')
    a(f'<radialGradient id="glowC" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{CORAL}" stop-opacity="{0.16 if dark else 0.10}"/><stop offset="1" stop-color="{CORAL}" stop-opacity="0"/></radialGradient>')
    a(f'<filter id="shadow" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#07050D" flood-opacity="{P["shadow_opacity"]}"/></filter>')
    a(f'<filter id="shadowSoft" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#07050D" flood-opacity="{0.38 if dark else 0.12}"/></filter>')
    a(f'<clipPath id="nowClip"><rect x="702" y="86" width="360" height="198" rx="24"/></clipPath>')
    a("</defs>")

    a('<g clip-path="url(#cardClip)">')
    a(f'<rect width="{W}" height="{H}" fill="{P["canvas"]}"/>')
    # soft glows
    a('<circle cx="1010" cy="110" r="330" fill="url(#glowV)"/>')
    a('<circle cx="620" cy="430" r="290" fill="url(#glowC)"/>')
    a(f'<circle cx="1132" cy="70" r="96" fill="none" stroke="{P["line"]}" stroke-width="1.2" stroke-dasharray="2 8" opacity=".9"/>')
    # dot grid between the bars
    a(f'<rect x="0" y="45" width="{W}" height="399" fill="url(#dots)"/>')

    # ---- Top bar ----------------------------------------------------------
    a(f'<rect x="0" y="0" width="{W}" height="45" fill="{P["frame"]}"/>')
    a(f'<path d="M0 45 H{W}" stroke="{P["line"]}" stroke-width="1"/>')
    # little four-tile mark
    for i, (dx, dy, col) in enumerate([(0, 0, "#6C4DFF"), (8, 0, CORAL), (0, 8, LIME), (8, 8, SKY)]):
        a(f'<rect x="{25 + dx}" y="{15 + dy}" width="6.5" height="6.5" rx="2" fill="{col}"/>')
    a(text_path("mono-semibold", "bhumika.fig", 50, 27, 12.5, P["ink"]))
    a(text_path("mono", "/  Profile — Cover", 138, 27, 12.5, P["soft"]))
    # right cluster
    right_x = 1174
    zoom_w = text_width("mono", "100%", 11.5)
    a(text_path("mono", "100%", right_x, 26.8, 11.5, P["soft"], anchor="end"))
    # chevron
    a(f'<path d="M {right_x - zoom_w - 13:g} 21.5 l 4 4 l 4 -4" fill="none" stroke="{P["soft"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    sep_x = right_x - zoom_w - 28
    a(f'<path d="M {sep_x:g} 14 V 31" stroke="{P["line_strong"]}" stroke-width="1"/>')
    live_x = sep_x - 14
    a(text_path("mono-medium", "live canvas", live_x, 26.8, 11.5, P["soft"], anchor="end"))
    live_w = text_width("mono-medium", "live canvas", 11.5)
    a(f'<circle cx="{live_x - live_w - 11:g}" cy="22.3" r="3.4" fill="{LIME}" stroke="{P["ink"]}" stroke-opacity=".18" stroke-width="1"/>')
    # avatars (Bhumika + you)
    a(avatar(sep_x - 190, 22.5, 9.5, P["accent_solid"], "B", P["frame"]))
    a(f'<circle cx="{sep_x - 172}" cy="22.5" r="9.5" fill="{CORAL}" stroke="{P["frame"]}" stroke-width="1.6"/>')
    a(text_path("sans-bold", "you", sep_x - 172, 25.9, 7.4, "#FFFFFF", anchor="middle"))
    a(text_path("mono", "2 here", sep_x - 158, 26.8, 11.5, P["soft"]))

    # ---- Left: identity ---------------------------------------------------
    # status pill
    pill_txt = "OPEN TO INTERNSHIPS & COLLABS"
    tw = text_width("mono-semibold", pill_txt, 11.5, 1.35)
    pill_x, pill_y, pill_h = 56, 70, 32
    pill_w = 30 + tw + 15
    a(f'<rect x="{pill_x}" y="{pill_y}" width="{pill_w:.1f}" height="{pill_h}" rx="16" fill="{P["pill_fill"]}" stroke="{P["line_strong"]}" stroke-width="1.2"/>')
    a(f'<circle cx="{pill_x + 17}" cy="{pill_y + 16}" r="8" fill="{LIME}" opacity=".22" class="ring-pulse"/>')
    a(f'<circle cx="{pill_x + 17}" cy="{pill_y + 16}" r="4" fill="{LIME}" stroke="{P["ink"]}" stroke-opacity=".25" stroke-width="1"/>')
    a(text_path("mono-semibold", pill_txt, pill_x + 30, pill_y + 20.4, 11.5, P["ink"], tracking=1.35))

    # name
    a(text_path("sans-bold", "Bhumika", 53, 193, 95, P["ink"], tracking=-1.2))
    a(text_path("serif-italic", "Jalhotra", 50, 299, 124, P["accent"], tracking=-0.5))
    jw = text_width("serif-italic", "Jalhotra", 124, -0.5)
    a(sparkle(50 + jw + 30, 246, 19, CORAL, cls="breathe"))
    a(sparkle(50 + jw + 58, 274, 8, LIME, cls="breathe"))

    # subtitle
    a(text_path("mono", "CS undergrad @ PW IOI  ·  UI/UX designer  ·  full-stack builder", 56, 343, 14.2, P["soft"], tracking=0.05))

    # selected tagline
    segs = [
        ("learning", "sans-semibold", 21, P["ink"], 0.2),
        (" → ", "sans-semibold", 21, P["accent"], 0.2),
        ("building", "sans-semibold", 21, P["ink"], 0.2),
        (" → ", "sans-semibold", 21, P["accent"], 0.2),
        ("improving", "sans-semibold", 21, P["ink"], 0.2),
    ]
    total_w = sum(text_width(f, t, s, tr) for t, f, s, _, tr in segs)
    box_x, box_y, box_h = 56, 370, 44
    box_w = total_w + 34
    a(f'<rect x="{box_x}" y="{box_y}" width="{box_w:.1f}" height="{box_h}" rx="4" fill="none" stroke="{P["accent"]}" stroke-width="1.7"/>')
    cx = box_x + 17
    for t, f, s, col, tr in segs:
        a(text_path(f, t, cx, box_y + 29, s, col, tracking=tr))
        cx += text_width(f, t, s, tr)
    for hx, hy in [(box_x, box_y), (box_x + box_w, box_y), (box_x, box_y + box_h), (box_x + box_w, box_y + box_h)]:
        a(f'<rect x="{hx - 4.2:.1f}" y="{hy - 4.2}" width="8.4" height="8.4" rx="1.8" fill="{P["handle"]}" stroke="{P["accent"]}" stroke-width="1.7"/>')
    # dimension label
    dim_txt = f"{int(round(box_w))} × {box_h}"
    dw = text_width("mono-semibold", dim_txt, 9.5)
    a(f'<rect x="{box_x + box_w / 2 - dw / 2 - 8:.1f}" y="{box_y + box_h + 6}" width="{dw + 16:.1f}" height="17" rx="4.5" fill="{P["accent"]}"/>')
    a(text_path("mono-semibold", dim_txt, box_x + box_w / 2, box_y + box_h + 18.2, 9.5, "#FFFFFF", anchor="middle"))
    # comment pin on the selection corner
    pin_x, pin_y = box_x + box_w + 3, box_y - 6
    a(f'<g class="float-a" style="animation-delay:-1.2s">')
    a(f'<circle cx="{pin_x:.1f}" cy="{pin_y}" r="14" fill="{CORAL}" stroke="{P["frame"]}" stroke-width="2.4"/>')
    a(f'<path d="M {pin_x - 6.5:.1f} {pin_y - 5} h 13 a 2.5 2.5 0 0 1 2.5 2.5 v 4 a 2.5 2.5 0 0 1 -2.5 2.5 h -6.5 l -4 3.4 v -3.4 h -2.5 a 2.5 2.5 0 0 1 -2.5 -2.5 v -4 a 2.5 2.5 0 0 1 2.5 -2.5 z" fill="#FFFFFF"/>')
    a("</g>")

    # ---- Right: now artboard ---------------------------------------------
    a('<g transform="rotate(-2.4 882 185)">')
    a(f'<rect x="702" y="86" width="360" height="198" rx="24" fill="url(#gradNow)" filter="url(#shadow)"/>')
    a('<g clip-path="url(#nowClip)">')
    # decorative inside artboard
    a('<circle cx="1042" cy="92" r="72" fill="none" stroke="#FFFFFF" stroke-opacity=".16" stroke-width="1.4"/>')
    a('<circle cx="1042" cy="92" r="46" fill="#FFFFFF" fill-opacity=".06"/>')
    a(sparkle(1010, 126, 10, LIME_TEXT, opacity=0.9))
    a("</g>")
    a('<rect x="702" y="86" width="360" height="198" rx="24" fill="none" stroke="#FFFFFF" stroke-opacity=".18" stroke-width="1.2"/>')
    # heading row
    a(f'<circle cx="731" cy="118" r="3.4" fill="{LIME}" class="pulse"/>')
    a(text_path("mono-semibold", "CURRENTLY BUILDING", 742, 122, 10.5, "#FFFFFF", tracking=1.3, opacity=0.88))
    # chip
    chip_txt = "in progress"
    chip_w = text_width("mono-semibold", chip_txt, 9.5, 0.6) + 22
    chip_x = 1042 - chip_w
    a(f'<rect x="{chip_x:.1f}" y="103" width="{chip_w:.1f}" height="23" rx="11.5" fill="#FFFFFF" fill-opacity=".14" stroke="#FFFFFF" stroke-opacity=".24" stroke-width="1"/>')
    a(text_path("mono-semibold", chip_txt, chip_x + chip_w / 2, 118.4, 9.5, "#FFFFFF", tracking=0.6, anchor="middle"))

    a(text_path("sans-bold", "Halfstep", 724, 166, 39, "#FFFFFF", tracking=-0.6))
    a(text_path("serif-italic", "making binary search click.", 725, 194, 23, LIME_TEXT, tracking=0.1))

    # binary search trace
    vals = ["3", "7", "11", "18", "25", "32", "41"]
    cell_w, cell_h, gap = 38, 28, 4
    arr_x, arr_y = 724, 210
    step0, step1, step2 = 3, 5, 4
    dim12 = {0, 1, 2, 3}
    dim2 = {5, 6}
    for i, v in enumerate(vals):
        x = arr_x + i * (cell_w + gap)
        classes = []
        if i in dim12:
            classes.append("dim12")
        if i in dim2:
            classes.append("dim2")
        wrapper_open = f'<g class="{" ".join(classes)}" opacity="0">' if classes else "<g>"
        a(wrapper_open)
        a(f'<rect x="{x}" y="{arr_y}" width="{cell_w}" height="{cell_h}" rx="7" fill="#FFFFFF" fill-opacity=".13" stroke="#FFFFFF" stroke-opacity=".14" stroke-width="1"/>')
        a(text_path("mono-medium", v, x + cell_w / 2, arr_y + 18.6, 11.5, "#FFFFFF", anchor="middle"))
        # dimming overlay uses a darker inset layer
        if classes:
            a(f'<rect x="{x}" y="{arr_y}" width="{cell_w}" height="{cell_h}" rx="7" fill="{P["dim"]}" fill-opacity=".72"/>')
        a("</g>")

    def highlight(x: float, text: str, cls: str) -> str:
        return (
            f'<g class="{cls}" opacity="{1 if cls == "hl0" else 0}">'
            f'<rect x="{x - 1}" y="{arr_y - 1}" width="{cell_w + 2}" height="{cell_h + 2}" rx="8" fill="{LIME}"/>'
            f'{text_path("mono-semibold", text, x + cell_w / 2, arr_y + 18.6, 11.5, "#17131F", anchor="middle")}'
            f"</g>"
        )

    for idx, cls in [(step0, "hl0"), (step1, "hl1"), (step2, "hl2")]:
        a(highlight(arr_x + idx * (cell_w + gap), vals[idx], cls))
    # tiny step captions under trace
    a(text_path("mono-medium", "lo", arr_x + 2, 255, 9, "#FFFFFF", opacity=0.55))
    a(text_path("mono-medium", "target: 25", 1042, 255, 9.5, "#FFFFFF", opacity=0.8, anchor="end"))
    a("</g>")

    # ---- Sticky note ------------------------------------------------------
    a('<g transform="rotate(4.2 1108 122)" filter="url(#shadowSoft)">')
    a(f'<path d="M 1040 72 a 6 6 0 0 1 6 -6 H 1170 a 6 6 0 0 1 6 6 V 160 L 1154 178 H 1046 a 6 6 0 0 1 -6 -6 Z" fill="{LIME}"/>')
    a('<path d="M 1176 160 L 1154 178 V 164 a 4 4 0 0 1 4 -4 Z" fill="#A9D133"/>')
    a(f'<g transform="rotate(0 1108 122)">')
    a(text_path("mono-semibold", "DESIGN × CODE", 1054, 88, 9.3, "#17131F", tracking=1.05))
    a(f'<path d="M 1054 97 H 1162" stroke="#17131F" stroke-opacity=".22" stroke-width="1"/>')
    s1 = fit_size("serif-italic", "no handoff", 92, 26)
    a(text_path("serif-italic", "no handoff", 1054, 124, s1, "#17131F", tracking=-0.1))
    a(text_path("serif-italic", "drama.", 1054, 150, 27, "#17131F", tracking=-0.1))
    a("</g>")
    a("</g>")

    # ---- Palette card -----------------------------------------------------
    a('<g transform="rotate(1.3 844 350)">')
    a(f'<rect x="714" y="306" width="258" height="88" rx="16" fill="{P["frame"]}" stroke="{P["line_strong"]}" stroke-width="1.2" filter="url(#shadowSoft)"/>')
    a(text_path("mono-semibold", "CURRENT PALETTE", 732, 328, 9.4, P["soft"], tracking=1.1))
    swatches = [
        (P["swatch_violet"], "#6C4DFF" if not dark else "#8B6CFF"),
        (CORAL, "#FF6B57"),
        (LIME, "#C9F24D"),
        (P["swatch_ink"], "#18151F" if not dark else "#F5F0E6"),
    ]
    for i, (col, label) in enumerate(swatches):
        sx = 732 + i * 57.5
        a(f'<rect x="{sx:.1f}" y="338" width="48" height="27" rx="8" fill="{col}" stroke="{P["line_strong"]}" stroke-opacity=".55" stroke-width=".8"/>')
        a(text_path("mono-medium", label, sx + 24, 380, 8.3, P["soft"], anchor="middle"))
    a("</g>")

    # ---- CTA button + click ring -----------------------------------------
    a(f'<rect x="986" y="330" width="152" height="46" rx="23" fill="{P["ink"]}" filter="url(#shadowSoft)"/>')
    a(text_path("sans-semibold", "see the work ↗", 1062, 358, 14.6, P["canvas"] if dark else "#FBF8F2", anchor="middle", tracking=0.1))
    a(f'<circle cx="1124" cy="356" r="12" fill="none" stroke="{CORAL}" stroke-width="2.2" class="click-ring" opacity="0"/>')

    # ---- Sparkles ---------------------------------------------------------
    a(sparkle(662, 128, 11, LIME, cls="twinkle"))
    a(sparkle(688, 214, 5.5, CORAL, cls="twinkle", opacity=0.9))
    a(plus(978, 418, 5, P["soft"], opacity=0.6))
    a(plus(598, 86, 5, P["soft"], opacity=0.55))
    a(sparkle(1130, 300, 7, P["accent"], cls="twinkle"))

    # ---- Bottom bar -------------------------------------------------------
    a(f'<path d="M0 444 H{W}" stroke="{P["line"]}" stroke-width="1"/>')
    a(f'<rect x="0" y="444" width="{W}" height="36" fill="{P["canvas"]}"/>')
    a(f'<circle cx="31" cy="462" r="3.6" fill="{MINT}" stroke="{P["ink"]}" stroke-opacity=".25" stroke-width="1"/>')
    a(text_path("mono-medium", "auto-saved", 41, 466, 10.5, P["soft"], tracking=0.4))
    # section index, right aligned
    nav = ["01 selected work", "02 toolkit", "03 dev mode", "04 outside the frame", "05 say hi"]
    nav_font, nav_size, nav_track = "mono-medium", 10.5, 0.85
    sep = "·"
    widths = [text_width(nav_font, s, nav_size, nav_track) for s in nav]
    sep_w = text_width(nav_font, sep, nav_size)
    nav_gap = 13
    total_nav = sum(widths) + (len(nav) - 1) * (sep_w + nav_gap * 2)
    nx = 1174 - total_nav
    for i, (label, w) in enumerate(zip(nav, widths)):
        a(text_path(nav_font, label, nx, 466, nav_size, P["accent"] if i == len(nav) - 1 else P["soft"], tracking=nav_track))
        nx += w
        if i < len(nav) - 1:
            nx += nav_gap
            a(text_path(nav_font, sep, nx, 466, nav_size, P["faint"], opacity=0.7))
            nx += sep_w + nav_gap

    # ---- Cursors (on top) -------------------------------------------------
    a(f'<g class="cursor-a" opacity="0">{cursor_tag(0, 0, P["accent_solid"], "Bhumika", P["handle"], "#FFFFFF")}</g>')
    a(f'<g class="cursor-b" opacity="0">{cursor_tag(0, 0, CORAL, "you", P["handle"], "#FFFFFF")}</g>')

    a("</g>")
    a("</svg>")
    return "\n".join(out) + "\n"




# ---------------------------------------------------------------------------
# PROJECT ARTBOARDS (self-contained, work on light + dark GitHub)
# ---------------------------------------------------------------------------
def header_row(num: str, filename: str, category: str, *, ink: str, soft: str, accent: str, chip_fill: str, chip_ink: str) -> str:
    """Shared top meta row for a work card (1200 wide)."""
    left = (
        sparkle(62, 37, 6, accent)
        + text_path("mono-semibold", f"FRAME {num} / {filename}", 78, 41, 10.5, soft, tracking=1.25)
    )
    cw = text_width("mono-semibold", category, 9.6, 1.1) + 28
    cx = 1144 - cw
    chip = (
        f'<rect x="{cx:.1f}" y="23" width="{cw:.1f}" height="27" rx="13.5" fill="{chip_fill}"/>'
        + text_path("mono-semibold", category, cx + cw / 2, 40.2, 9.6, chip_ink, tracking=1.1, anchor="middle")
    )
    return left + chip


def tag_chips(tags: list[str], x: int, y: int, *, text_color: str, stroke: str, fill: str = "none", rx: float = 16, h: float = 31, sw: float = 1.2, font: str = "mono-medium", size: float = 10.8, gap: float = 8, hard_shadow: str | None = None) -> str:
    parts: list[str] = []
    cx = x
    for tag in tags:
        w = text_width(font, tag, size, 0.2) + 26
        if hard_shadow:
            parts.append(f'<rect x="{cx + 3:.1f}" y="{y + 3}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{hard_shadow}"/>')
        parts.append(f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        parts.append(text_path(font, tag, cx + w / 2, y + h / 2 + size * 0.36, size, text_color, tracking=0.2, anchor="middle"))
        cx += w + gap
    return "".join(parts)


def work_shell_open(theme_bg: str, dot: str, title: str, desc: str, extra_defs: str = "") -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-labelledby="title desc">'
        f'<title id="title">{esc(title)}</title><desc id="desc">{esc(desc)}</desc>'
        "<defs>"
        '<clipPath id="outer"><rect x="0.5" y="0.5" width="1199" height="299" rx="26"/></clipPath>'
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="translate(4 4)"><circle cx="1.25" cy="1.25" r="1.1" fill="{dot}"/></pattern>'
        f"{extra_defs}"
        "</defs>"
        '<g clip-path="url(#outer)">'
        f'<rect width="1200" height="300" fill="{theme_bg}"/>'
        '<rect width="1200" height="300" fill="url(#dots)"/>'
    )


def work_shell_close(border: str) -> str:
    return f'<rect x="0.5" y="0.5" width="1199" height="299" rx="26" fill="none" stroke="{border}" stroke-width="1.2"/></g></svg>'


# ---- 01 · Halfstep ---------------------------------------------------------
def build_work_halfstep() -> str:
    bg = "#0D0F27"
    ink = "#F6F1E8"
    soft = "#A7A6C4"
    accent = LIME
    win_bg = "#141A3D"
    win_bar = "#1B224E"
    win_line = "#3A478C"
    cell_bg = "#222C68"
    cell_line = "#43529F"
    dim = "#0B0E25"

    extra_defs = (
        '<clipPath id="win"><rect x="716" y="48" width="436" height="212" rx="18"/></clipPath>'
        f'<linearGradient id="hsGlow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8B6CFF" stop-opacity=".24"/><stop offset="1" stop-color="#8B6CFF" stop-opacity="0"/></linearGradient>'
    )
    s = work_shell_open(
        bg,
        "#252A58",
        "Halfstep — AI tutor for binary search",
        "An AI tutor that makes binary search finally click, with interactive traces, targeted hints, and step-by-step visual replays.",
        extra_defs,
    )
    s += """
    <style>
      .pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2.2s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.5); opacity: .45; } }
      .hl0, .hl1, .hl2, .dim12, .dim2 { animation-duration: 8s; animation-iteration-count: infinite; animation-timing-function: ease-in-out; }
      .hl0 { animation-name: hl0; } .hl1 { animation-name: hl1; } .hl2 { animation-name: hl2; }
      .dim12 { animation-name: dim12; } .dim2 { animation-name: dim2; }
      @keyframes hl0 { 0%,29% { opacity: 1; } 33%,89% { opacity: 0; } 93%,100% { opacity: 1; } }
      @keyframes hl1 { 0%,29% { opacity: 0; } 33%,57% { opacity: 1; } 61%,100% { opacity: 0; } }
      @keyframes hl2 { 0%,57% { opacity: 0; } 61%,88% { opacity: 1; } 93%,100% { opacity: 0; } }
      @keyframes dim12 { 0%,29% { opacity: 0; } 33%,89% { opacity: 1; } 93%,100% { opacity: 0; } }
      @keyframes dim2 { 0%,57% { opacity: 0; } 61%,88% { opacity: 1; } 93%,100% { opacity: 0; } }
      .check { stroke-dasharray: 16; stroke-dashoffset: 16; animation: check 8s ease-in-out infinite; }
      @keyframes check { 0%,57% { stroke-dashoffset: 16; } 66%,88% { stroke-dashoffset: 0; } 93%,100% { stroke-dashoffset: 16; } }
      .nudge { animation: nudge 3.2s ease-in-out infinite; }
      @keyframes nudge { 0%,100% { transform: translateX(0); } 50% { transform: translateX(4px); } }
      @media (prefers-reduced-motion: reduce) {
        * { animation: none !important; }
        .hl0 { opacity: 1; } .hl1, .hl2, .dim12, .dim2 { opacity: 0; }
        .check { stroke-dashoffset: 0; }
      }
    </style>
    """
    # soft glow
    s += '<circle cx="1090" cy="70" r="230" fill="url(#hsGlow)"/>'
    s += header_row("01", "halfstep.fig", "AI × EDUCATION", ink=ink, soft=soft, accent=LIME, chip_fill=LIME, chip_ink="#14162F")

    # left copy
    s += text_path("sans-bold", "Halfstep", 54, 110, 60, ink, tracking=-0.9)
    desc_lines = [
        "An AI tutor that makes binary search finally click —",
        "with interactive traces, targeted hints, and visual replays.",
    ]
    size = min(fit_size("sans-medium", line, 592, 17.4) for line in desc_lines)
    s += text_path("sans-medium", desc_lines[0], 56, 151, size, soft)
    s += text_path("sans-medium", desc_lines[1], 56, 179, size, soft)
    s += tag_chips(["Next.js", "TypeScript", "AI tutor", "Education"], 56, 205, text_color="#D9D6EE", stroke="#3C4480", fill="#171C42")
    s += sparkle(62, 271, 6, LIME)
    s += text_path("serif-italic", "the “aha” moment, replayed.", 77, 278, 19.5, "#BFD4FF", tracking=0.1)

    # window chrome
    s += '<g clip-path="url(#win)">'
    s += f'<rect x="716" y="48" width="436" height="212" fill="{win_bg}"/>'
    s += f'<rect x="716" y="48" width="436" height="30" fill="{win_bar}"/>'
    s += f'<path d="M716 78 H1152" stroke="{win_line}" stroke-width="1"/>'
    for i, col in enumerate([CORAL, YELLOW, MINT]):
        s += f'<circle cx="{734 + i * 14}" cy="63" r="3.6" fill="{col}"/>'
    s += text_path("mono-medium", "halfstep — binary search trace", 934, 66.6, 9.6, soft, anchor="middle", tracking=0.2)

    # tutor bubble
    s += f'<rect x="734" y="94" width="288" height="38" rx="19" fill="#1E285E" stroke="{cell_line}" stroke-width="1.2"/>'
    s += f'<circle cx="754" cy="113" r="11.5" fill="{LIME}"/>'
    s += text_path("sans-bold", "H", 754, 117.4, 12, "#15172E", anchor="middle")
    s += text_path("sans-medium", "Is 25 too high or too low?", 774, 117.6, 13.6, "#FFFFFF")
    # progress chip
    chip_lbl = "3 steps · 1 aha"
    cw = text_width("mono-semibold", chip_lbl, 9.4, 0.5) + 24
    cx = 1134 - cw
    s += f'<rect x="{cx:.1f}" y="97" width="{cw:.1f}" height="31" rx="15.5" fill="none" stroke="{cell_line}" stroke-width="1.1"/>'
    s += text_path("mono-semibold", chip_lbl, cx + cw / 2, 116, 9.4, "#C7C4E6", tracking=0.5, anchor="middle")

    # binary search trace
    vals = ["3", "7", "11", "18", "25", "32", "41"]
    cw, ch, gap = 46, 40, 6
    ax, ay = 734, 148
    dim12 = {0, 1, 2, 3}
    dim2 = {5, 6}
    for i, v in enumerate(vals):
        x = ax + i * (cw + gap)
        classes = []
        if i in dim12:
            classes.append("dim12")
        if i in dim2:
            classes.append("dim2")
        s += f'<g class="{" ".join(classes)}" opacity="0">' if classes else "<g>"
        s += f'<rect x="{x}" y="{ay}" width="{cw}" height="{ch}" rx="10" fill="{cell_bg}" stroke="{cell_line}" stroke-width="1.2"/>'
        s += text_path("mono-medium", v, x + cw / 2, ay + 25, 12.5, "#EDEBFF", anchor="middle")
        if classes:
            s += f'<rect x="{x}" y="{ay}" width="{cw}" height="{ch}" rx="10" fill="{dim}" fill-opacity=".8"/>'
        s += "</g>"

    def hl(idx: int, cls: str) -> str:
        x = ax + idx * (cw + gap)
        out = (
            f'<g class="{cls}" opacity="{1 if cls == "hl0" else 0}">'
            f'<rect x="{x - 1.5}" y="{ay - 1.5}" width="{cw + 3}" height="{ch + 3}" rx="11" fill="{LIME}"/>'
            + text_path("mono-semibold", vals[idx], x + cw / 2, ay + 25, 12.5, "#15172E", anchor="middle")
            + "</g>"
        )
        if idx == 4:
            out = (
                f'<g class="{cls}" opacity="0">'
                f'<rect x="{x - 1.5}" y="{ay - 1.5}" width="{cw + 3}" height="{ch + 3}" rx="11" fill="{LIME}"/>'
                + text_path("mono-semibold", vals[idx], x + cw / 2, ay + 25, 12.5, "#15172E", anchor="middle")
                + f'<circle cx="{x + cw - 2}" cy="{ay - 2}" r="10" fill="{MINT}" stroke="{win_bg}" stroke-width="2.5"/>'
                + f'<path d="M {x + cw - 6.5} {ay - 2.5} l 3 3.2 l 6 -6.5" fill="none" stroke="#0F2B24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" class="check"/>'
                + "</g>"
            )
        return out

    s += hl(3, "hl0") + hl(5, "hl1") + hl(4, "hl2")

    # caption row
    s += f'<circle cx="739" cy="218" r="3.4" fill="{LIME}" class="pulse"/>'
    s += text_path("mono-medium", "target = 25", 750, 222, 10.4, "#D3D0EE", tracking=0.3)
    s += text_path("mono-medium", "binary search · O(log n)", 1134, 222, 10.4, soft, anchor="end", tracking=0.3)
    s += "</g>"
    s += f'<rect x="716" y="48" width="436" height="212" rx="18" fill="none" stroke="{win_line}" stroke-width="1.3"/>'
    s += work_shell_close("#FFFFFF", )
    # add opacity to outer border by replacing once (keeps helper simple)
    s = s.replace('<rect x="0.5" y="0.5" width="1199" height="299" rx="26" fill="none" stroke="#FFFFFF" stroke-width="1.2"/>', '<rect x="0.5" y="0.5" width="1199" height="299" rx="26" fill="none" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="1.2"/>')
    return s


# ---- 02 · FixTrace ---------------------------------------------------------
def build_work_fixtrace() -> str:
    bg = "#0A181A"
    ink = "#F6F1E8"
    soft = "#9DB3B6"
    win_bg = "#0F2326"
    win_bar = "#142C30"
    win_line = "#2A4D52"
    node_bg = "#142D31"
    node_line = "#2F565C"
    extra_defs = (
        '<clipPath id="win"><rect x="716" y="48" width="436" height="212" rx="18"/></clipPath>'
        '<radialGradient id="ftGlow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#7CE8C1" stop-opacity=".20"/><stop offset="1" stop-color="#7CE8C1" stop-opacity="0"/></radialGradient>'
    )
    s = work_shell_open(
        bg,
        "#183236",
        "FixTrace — AI incident response with memory",
        "An AI incident-response sidekick with long-term memory, so every outage makes the next one faster to solve.",
        extra_defs,
    )
    s += """
    <style>
      .pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2.3s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.55); opacity: .45; } }
      .flow1 { animation: flow1 2.1s linear infinite; }
      @keyframes flow1 { 0% { transform: translateX(0); opacity: 0; } 15% { opacity: 1; } 85% { opacity: 1; } 100% { transform: translateX(24px); opacity: 0; } }
      .flow2 { animation: flow2 2.1s linear .55s infinite; }
      @keyframes flow2 { 0% { transform: translateX(0); opacity: 0; } 15% { opacity: 1; } 85% { opacity: 1; } 100% { transform: translateX(28px); opacity: 0; } }
      .flow3 { animation: flow3 2.1s linear 1.1s infinite; }
      @keyframes flow3 { 0% { transform: translateX(0); opacity: 0; } 15% { opacity: 1; } 85% { opacity: 1; } 100% { transform: translateX(28px); opacity: 0; } }
      .check { stroke-dasharray: 18; stroke-dashoffset: 18; animation: check 6.5s ease-in-out infinite; }
      @keyframes check { 0%,30% { stroke-dashoffset: 18; } 48%,90% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: 18; } }
      .mem { transform-box: fill-box; transform-origin: center; animation: mem 4s ease-in-out infinite; }
      @keyframes mem { 0%,100% { opacity: .75; } 50% { opacity: 1; } }
      @media (prefers-reduced-motion: reduce) {
        * { animation: none !important; }
        .flow1, .flow2, .flow3 { opacity: 0; }
        .check { stroke-dashoffset: 0; }
      }
    </style>
    """
    s += '<circle cx="1030" cy="98" r="250" fill="url(#ftGlow)"/>'
    s += header_row("02", "fixtrace.fig", "AI × DEVTOOLS", ink=ink, soft=soft, accent=MINT, chip_fill=MINT, chip_ink="#08201C")

    # left copy
    s += text_path("sans-bold", "FixTrace", 54, 110, 60, ink, tracking=-0.9)
    desc_lines = [
        "An AI incident-response sidekick with long-term memory —",
        "so every outage makes the next one faster to solve.",
    ]
    size = min(fit_size("sans-medium", line, 592, 17.4) for line in desc_lines)
    s += text_path("sans-medium", desc_lines[0], 56, 151, size, "#B9CACB")
    s += text_path("sans-medium", desc_lines[1], 56, 179, size, "#B9CACB")
    s += tag_chips(["React 19", "FastAPI", "Groq", "Hindsight memory"], 56, 205, text_color="#CFE1E1", stroke="#2E5156", fill="#12292C")
    s += sparkle(62, 271, 6, MINT)
    s += text_path("serif-italic", "memory for the worst day at work.", 77, 278, 19.5, "#A9EAD8", tracking=0.1)

    # window chrome
    s += '<g clip-path="url(#win)">'
    s += f'<rect x="716" y="48" width="436" height="212" fill="{win_bg}"/>'
    s += f'<rect x="716" y="48" width="436" height="30" fill="{win_bar}"/>'
    s += f'<path d="M716 78 H1152" stroke="{win_line}" stroke-width="1"/>'
    for i, col in enumerate([CORAL, YELLOW, MINT]):
        s += f'<circle cx="{734 + i * 14}" cy="63" r="3.6" fill="{col}"/>'
    s += text_path("mono-medium", "fixtrace — incident memory", 934, 66.6, 9.6, soft, anchor="middle", tracking=0.2)

    # top status row
    s += f'<circle cx="741" cy="100" r="3.6" fill="{MINT}" class="pulse"/>'
    s += text_path("mono-medium", "Hindsight memory", 752, 103.8, 10.4, "#CFE1E1", tracking=0.25)
    chip_lbl = "GROQ · GPT-OSS-120B"
    cw = text_width("mono-semibold", chip_lbl, 8.8, 0.55) + 24
    cx = 1134 - cw
    s += f'<rect x="{cx:.1f}" y="87" width="{cw:.1f}" height="26" rx="13" fill="none" stroke="{node_line}" stroke-width="1.1"/>'
    s += text_path("mono-semibold", chip_lbl, cx + cw / 2, 103.4, 8.8, "#B7D1D2", tracking=0.55, anchor="middle")

    # connectors (behind nodes)
    s += f'<path d="M 856 177 H 884" stroke="#3B666C" stroke-width="1.6" stroke-dasharray="3 4" stroke-linecap="round"/>'
    s += f'<path d="M 1002 177 H 1036" stroke="#3B666C" stroke-width="1.6" stroke-dasharray="3 4" stroke-linecap="round"/>'
    s += f'<g class="flow1"><circle cx="859" cy="177" r="3.4" fill="{CORAL}"/></g>'
    s += f'<g class="flow2"><circle cx="1005" cy="177" r="3.4" fill="{MINT}"/></g>'

    # node 1 — incident
    s += f'<rect x="732" y="132" width="122" height="90" rx="14" fill="{node_bg}" stroke="{node_line}" stroke-width="1.2"/>'
    s += text_path("mono-semibold", "INCIDENT", 746, 153, 8.6, CORAL, tracking=1.2)
    s += f'<circle cx="838" cy="150" r="3.2" fill="{CORAL}" class="pulse"/>'
    s += text_path("sans-semibold", "checkout-api", 746, 177, 15.2, "#FFFFFF", tracking=-0.1)
    s += text_path("mono", "SEV-1 · 500s spiking", 746, 197, 9.4, soft)

    # node 2 — hindsight memory (stacked)
    s += f'<rect x="900" y="121" width="112" height="100" rx="16" fill="#122E32" stroke="{node_line}" stroke-width="1" opacity=".45"/>'
    s += f'<rect x="896" y="124" width="112" height="100" rx="16" fill="#153338" stroke="{node_line}" stroke-width="1" opacity=".7"/>'
    s += f'<rect x="892" y="127" width="112" height="100" rx="16" fill="#1A3C40" stroke="{MINT}" stroke-opacity=".55" stroke-width="1.3" class="mem"/>'
    s += text_path("mono-semibold", "MEMORY", 906, 149, 8.6, SKY, tracking=1.2)
    s += text_path("sans-semibold", "Hindsight", 906, 173, 15.2, "#FFFFFF", tracking=-0.1)
    s += text_path("mono-medium", "3 matches", 906, 193, 9.6, MINT)
    for i, w in enumerate([66, 48, 54]):
        s += f'<rect x="906" y="{202 + i * 6}" width="{w}" height="2.6" rx="1.3" fill="#FFFFFF" opacity="{0.28 - i * 0.07:.2f}"/>'

    # node 3 — runbook
    s += f'<rect x="1038" y="132" width="100" height="90" rx="14" fill="{node_bg}" stroke="{node_line}" stroke-width="1.2"/>'
    s += text_path("mono-semibold", "RUNBOOK", 1052, 153, 8.6, MINT, tracking=1.2)
    s += text_path("sans-semibold", "Fix found", 1052, 177, 15.2, "#FFFFFF", tracking=-0.1)
    s += text_path("mono", "92% match", 1052, 197, 9.4, soft)
    s += f'<circle cx="1118" cy="149" r="9" fill="{MINT}"/>'
    s += '<path d="M 1114 149.2 l 2.8 3 l 5.2 -5.8" fill="none" stroke="#0C2A24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="check"/>'

    # caption row
    s += text_path("mono-medium", "recall → reason → resolve", 734, 244, 10.2, "#B7CFD0", tracking=0.3)
    s += text_path("mono-medium", "learns from verified fixes", 1134, 244, 10.2, soft, anchor="end", tracking=0.3)
    s += "</g>"
    s += f'<rect x="716" y="48" width="436" height="212" rx="18" fill="none" stroke="{win_line}" stroke-width="1.3"/>'
    s += work_shell_close("#FFFFFF")
    s = s.replace('<rect x="0.5" y="0.5" width="1199" height="299" rx="26" fill="none" stroke="#FFFFFF" stroke-width="1.2"/>', '<rect x="0.5" y="0.5" width="1199" height="299" rx="26" fill="none" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="1.2"/>')
    return s


# ---- 03 · Impulse.ai -------------------------------------------------------
def build_work_impulse() -> str:
    bg = "#DDFB6E"
    ink = "#16131D"
    soft = "#3D3A2A"
    cream = "#FFFDF4"
    extra_defs = (
        '<clipPath id="win"><rect x="716" y="48" width="436" height="212" rx="8"/></clipPath>'
    )
    s = work_shell_open(
        bg,
        "#9DBA41",
        "Impulse.ai — brutally honest AI shopping assistant",
        "Your bank account's aggressively honest best friend: a shopping assistant that serves Girl Math justifications and savage reality checks from any product URL.",
        extra_defs,
    )
    s += """
    <style>
      .stamp { transform-box: fill-box; transform-origin: center; animation: stamp 5.4s cubic-bezier(.2,.8,.2,1) infinite; }
      @keyframes stamp { 0%, 52%, 100% { transform: rotate(0deg) scale(1); } 60% { transform: rotate(-6deg) scale(1.09); } 72% { transform: rotate(0deg) scale(1); } }
      .pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.5); opacity: .45; } }
      .twinkle { transform-box: fill-box; transform-origin: center; animation: twinkle 3.4s ease-in-out infinite; }
      @keyframes twinkle { 0%,100% { transform: scale(.7) rotate(0deg); opacity: .5; } 50% { transform: scale(1.15) rotate(22deg); opacity: 1; } }
      @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
    </style>
    """
    # header
    s += header_row("03", "impulse.fig", "AI × E-COMMERCE", ink=ink, soft=ink, accent=ink, chip_fill=ink, chip_ink=LIME)
    # top-right decorative halftone dots
    for ix in range(5):
        for iy in range(3):
            s += f'<circle cx="{1140 + ix * 9}" cy="{32 + iy * 9}" r="2.2" fill="{ink}" opacity=".13"/>'
    # left copy
    w_imp = text_width("sans-bold", "Impulse", 60, -0.9)
    s += text_path("sans-bold", "Impulse", 54, 110, 60, ink, tracking=-0.9)
    s += text_path("serif-italic", ".ai", 56 + w_imp + 2, 111, 66, ink, tracking=-1)
    desc_lines = [
        "Your bank account's aggressively honest best friend — a",
        "shopping assistant that serves Girl Math and reality checks.",
    ]
    size = min(fit_size("sans-medium", line, 592, 17.4) for line in desc_lines)
    s += text_path("sans-medium", desc_lines[0], 56, 151, size, ink, opacity=0.82)
    s += text_path("sans-medium", desc_lines[1], 56, 179, size, ink, opacity=0.82)
    s += tag_chips(["Gemini", "Anakin.io", "React 19", "Hackathon"], 56, 205, text_color=ink, stroke=ink, fill=bg, rx=7, h=31, sw=1.6, font="mono-semibold", size=10.4, gap=9, hard_shadow=ink)
    s += sparkle(62, 271, 6, ink)
    s += text_path("serif-italic", "adds friction to one-click checkout.", 77, 278, 19.5, ink, tracking=0.1)

    # window shadow + frame
    s += f'<rect x="722" y="55" width="436" height="212" rx="9" fill="{ink}"/>'
    s += '<g clip-path="url(#win)">'
    s += f'<rect x="716" y="48" width="436" height="212" fill="{cream}"/>'
    s += f'<rect x="716" y="48" width="436" height="30" fill="{ink}"/>'
    for i, col in enumerate([CORAL, YELLOW, MINT]):
        s += f'<circle cx="{734 + i * 14}" cy="63" r="3.8" fill="{col}" stroke="{cream}" stroke-width="1"/>'
    s += text_path("mono-semibold", "impulse.ai — verdict", 934, 66.6, 9.6, LIME, anchor="middle", tracking=0.5)

    # URL bar
    s += f'<rect x="734" y="92" width="268" height="35" rx="6" fill="#FFFFFF" stroke="{ink}" stroke-width="2"/>'
    # tiny link/globe icon
    s += f'<circle cx="751" cy="109.5" r="6" fill="none" stroke="{ink}" stroke-width="1.6"/><path d="M745 109.5 H757 M751 103.5 C 755 107 755 112 751 115.5 M751 103.5 C 747 107 747 112 751 115.5" fill="none" stroke="{ink}" stroke-width="1.2"/>'
    s += text_path("mono-medium", "myntra.com/p/white-sneakers", 765, 113.4, 10.3, ink)
    # analyze button
    s += f'<rect x="1014" y="95" width="120" height="35" rx="6" fill="{ink}"/>'
    s += text_path("mono-semibold", "ANALYZE ↗", 1074, 116.4, 10.5, LIME, anchor="middle", tracking=0.7)

    # verdict ticket
    s += '<g transform="rotate(-1.6 858 187)">'
    s += f'<rect x="739" y="143" width="250" height="94" rx="7" fill="{ink}"/>'
    s += f'<rect x="733" y="137" width="250" height="94" rx="7" fill="#FFF8D2" stroke="{ink}" stroke-width="2"/>'
    s += f'<path d="M 749 146 v 76" stroke="{CORAL}" stroke-width="4" stroke-dasharray="1 0" stroke-linecap="round"/>'
    s += text_path("mono-semibold", "THE VERDICT", 760, 158, 8.8, ink, tracking=1.35, opacity=0.72)
    s += text_path("serif-italic", "Girl math says yes.", 760, 189, 27.5, ink, tracking=-0.2)
    s += text_path("sans-medium", "reality check: proceed with caution.", 760, 213, 10.6, ink, opacity=0.78)
    s += "</g>"

    # stamp
    s += '<g transform="rotate(5.5 1070 184)">'
    s += f'<rect x="1015" y="147" width="122" height="88" rx="9" fill="{ink}"/>'
    s += '<g class="stamp">'
    s += f'<rect x="1009" y="140" width="122" height="88" rx="9" fill="{CORAL}" stroke="{ink}" stroke-width="2.6"/>'
    s += f'<rect x="1017" y="148" width="106" height="72" rx="5" fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width="1.2"/>'
    s += text_path("mono-semibold", "CERTIFIED", 1070, 164, 9.2, ink, tracking=1.6, anchor="middle")
    s += text_path("serif-italic", "Girl Math", 1070, 190, 26, ink, anchor="middle", tracking=-0.2)
    s += text_path("mono-semibold", "100% ENABLER", 1070, 207.5, 8.2, ink, tracking=1.25, anchor="middle")
    s += "</g>"
    s += "</g>"
    # little stamp sparkle
    s += sparkle(1136, 136, 8, ink, cls="twinkle")
    s += sparkle(1000, 236, 5.5, CORAL, cls="twinkle", opacity=0.9)
    s += "</g>"  # /win clip
    s += f'<rect x="716" y="48" width="436" height="212" rx="8" fill="none" stroke="{ink}" stroke-width="2.4"/>'
    s += "</g>"  # /outer clip
    s += f'<rect x="0.5" y="0.5" width="1199" height="299" rx="26" fill="none" stroke="{ink}" stroke-opacity=".28" stroke-width="1.2"/>'
    s += "</svg>"
    return s


# ---------------------------------------------------------------------------
# CONTACT CTA
# ---------------------------------------------------------------------------
def build_cta(theme: str) -> str:
    """Closing artboard. Light theme = ink card; dark theme = acid-lime card."""
    dark = theme == "dark"
    if dark:
        bg, ink, soft, line, dot = "#DDFB6E", "#16131D", "#4B482F", "#B5D34A", "#9BB83E"
        accent, hi, btn_bg, btn_ink, ring = "#16131D", "#16131D", "#16131D", "#DDFB6E", CORAL
        cursor_col, cursor_txt, cursor_outline = CORAL, "#FFFFFF", "#16131D"
        spark1, spark2 = CORAL, "#16131D"
    else:
        bg, ink, soft, line, dot = "#15121C", "#F6F1E8", "#B7B0C7", "#2B2538", "#2A2438"
        accent, hi, btn_bg, btn_ink, ring = LIME, LIME, CORAL, "#17131F", "#F6F1E8"
        cursor_col, cursor_txt, cursor_outline = CORAL, "#FFFFFF", "#15121C"
        spark1, spark2 = LIME, CORAL

    W, H = 1200, 224
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">
<title id="title">Good things start with a “hey.”</title>
<desc id="desc">Open to internships, collaborations, and unreasonably ambitious ideas. Say hello at bhumikajalhotra7788@gmail.com.</desc>
<defs>
  <clipPath id="ctaClip"><rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="26"/></clipPath>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="translate(4 4)"><circle cx="1.25" cy="1.25" r="1.1" fill="{dot}"/></pattern>
  <filter id="btnShadow" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#000000" flood-opacity="{0.28 if dark else 0.32}"/></filter>
</defs>
<style>
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-in-out infinite; }}
  @keyframes pulse {{ 0%,100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.5); opacity: .45; }} }}
  .twinkle {{ transform-box: fill-box; transform-origin: center; animation: twinkle 3.8s ease-in-out infinite; }}
  @keyframes twinkle {{ 0%,100% {{ transform: scale(.75) rotate(0deg); opacity: .5; }} 50% {{ transform: scale(1.15) rotate(25deg); opacity: 1; }} }}
  .spin {{ transform-box: fill-box; transform-origin: center; animation: spin 22s linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .cta-cursor {{ animation: ctaCursor 5.6s cubic-bezier(.4,0,.2,1) infinite; transform: translate(1096px, 102px); }}
  @keyframes ctaCursor {{
    0%   {{ transform: translate(1136px, 186px); opacity: 0; }}
    10%  {{ transform: translate(1124px, 162px); opacity: 1; }}
    32%  {{ transform: translate(1096px, 102px); }}
    58%  {{ transform: translate(1096px, 102px); }}
    74%  {{ transform: translate(1110px, 106px); }}
    90%  {{ transform: translate(1124px, 158px); opacity: 1; }}
    100% {{ transform: translate(1136px, 184px); opacity: 0; }}
  }}
  .click-ring {{ transform-box: fill-box; transform-origin: center; animation: clickRing 5.6s ease-out infinite; }}
  @keyframes clickRing {{
    0%, 54% {{ transform: scale(.2); opacity: 0; }}
    57% {{ transform: scale(.45); opacity: .9; }}
    80%, 100% {{ transform: scale(2.2); opacity: 0; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .cta-cursor {{ opacity: 1; transform: translate(1096px, 102px); }} }}
</style>
<g clip-path="url(#ctaClip)">
  <rect width="{W}" height="{H}" fill="{bg}"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <circle cx="1090" cy="112" r="170" fill="none" stroke="{line}" stroke-width="1.2" stroke-dasharray="3 8" opacity=".9"/>
  <circle cx="1090" cy="112" r="112" fill="none" stroke="{line}" stroke-width="1.2" opacity=".6"/>
'''
    # eyebrow
    s += f'<circle cx="63" cy="47" r="8" fill="{CORAL}" opacity=".2" class="pulse"/>'
    s += f'<circle cx="63" cy="47" r="4" fill="{CORAL}" stroke="{ink}" stroke-opacity=".2" stroke-width="1"/>'
    s += text_path("mono-semibold", "05 / LET’S COLLABORATE", 78, 51.5, 11.5, hi, tracking=1.5)

    # headline
    parts = [
        ("good things start with a ", "serif-italic", 57, ink, -0.2),
        ("“hey.”", "serif-italic", 57, accent, -0.2),
    ]
    total = sum(text_width(f, t, sz, tr) for t, f, sz, _, tr in parts)
    size_scale = min(1.0, 760 / total)
    x = 54
    for t, f, sz, col, tr in parts:
        s += text_path(f, t, x, 128, sz * size_scale, col, tracking=tr * size_scale)
        x += text_width(f, t, sz * size_scale, tr * size_scale)
    jw = x
    s += sparkle(jw + 22, 94, 11, spark1, cls="twinkle")
    s += text_path("sans-medium", "Open to internships, collaborations, and unreasonably ambitious ideas.", 58, 171, 16.2, soft, tracking=0.05)
    s += text_path("mono", "bhumikajalhotra7788@gmail.com", 58, 199, 11.2, soft, opacity=0.78, tracking=0.2)

    # right: button + click ring + cursor
    bx, by, bw, bh = 954, 74, 168, 48
    s += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="24" fill="{btn_bg}" filter="url(#btnShadow)"/>'
    s += text_path("sans-semibold", "say hello ↗", bx + bw / 2 - 5, by + 29.5, 16.2, btn_ink, anchor="middle", tracking=0.1)
    s += f'<circle cx="1096" cy="102" r="12" fill="none" stroke="{ring}" stroke-width="2.2" class="click-ring" opacity="0"/>'
    s += text_path("mono-medium", "open to internships & collabs", 1038, 162, 10.4, soft, anchor="middle", tracking=0.35)

    # sparkles
    s += sparkle(926, 52, 7, spark2, cls="twinkle")
    s += sparkle(1146, 58, 8, spark1, cls="twinkle")

    # cursor
    s += f'<g class="cta-cursor">{cursor_tag(0, 0, cursor_col, "you", cursor_outline, cursor_txt)}</g>'
    s += "</g>"
    s += f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="26" fill="none" stroke="{line}" stroke-width="1.2"/>'
    s += "</svg>"
    return s


# ---------------------------------------------------------------------------
def main() -> None:
    os.makedirs(ASSETS, exist_ok=True)
    outputs = {
        "hero-light.svg": lambda: build_hero("light"),
        "hero-dark.svg": lambda: build_hero("dark"),
        "work-halfstep.svg": build_work_halfstep,
        "work-fixtrace.svg": build_work_fixtrace,
        "work-impulse.svg": build_work_impulse,
        "cta-light.svg": lambda: build_cta("light"),
        "cta-dark.svg": lambda: build_cta("dark"),
    }
    for name, builder in outputs.items():
        path = os.path.join(ASSETS, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(builder())
        print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
