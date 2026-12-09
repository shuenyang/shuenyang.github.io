#!/usr/bin/env python3
"""WCAG 2.x contrast check for every text/background pair site.css uses.

Standard library only. Run from anywhere: python scripts/check_contrast.py
Reads the brand tokens from the :root block of site.css, so the table always
reflects the real values. Exits non-zero if any pair is below its minimum:
4.5:1 for normal text, 3:1 for large text and UI components (borders,
focus rings). Purely decorative strokes (orange rules, steel hairlines) are
listed for information with no minimum, as WCAG exempts them.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
css = (ROOT / "site.css").read_text(encoding="utf-8")
root = re.search(r":root\{(.*?)\n\}", css, re.S).group(1)
T = {m.group(1): m.group(2) for m in re.finditer(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})", root)}
T["white"] = "#FFFFFF"


def rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def over(fg_hex, alpha, bg_hex):
    """Composite a translucent colour over an opaque one."""
    f, b = rgb(fg_hex), rgb(bg_hex)
    return "#" + "".join(f"{round((alpha * x + (1 - alpha) * y) * 255):02X}" for x, y in zip(f, b))


def lum(h):
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb(h)]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


nav_hover = over(T["offwhite"], 0.06, T["navy"])   # nav hover/current background
code_bg = over(T["steel"], 0.16, T["offwhite"])    # --steel-tint over off-white

# (foreground, background, minimum or None for decorative, where it is used)
PAIRS = [
    ("navy", "offwhite", 4.5, "headings, lede, labels, strong, code text"),
    ("graphite", "offwhite", 4.5, "body text, dates, chips, captions, meta, footer"),
    ("orange-ink", "offwhite", 4.5, "links, back link, post-title hover, form success"),
    ("error", "offwhite", 4.5, "contact form error message"),
    ("navy", code_bg, 4.5, "inline code"),
    ("navy", "white", 4.5, "form field text"),
    ("graphite", "white", 3.0, "form field border (UI)"),
    ("graphite", "offwhite", 3.0, "form field border vs page (UI)"),
    ("orange-ink", "offwhite", 3.0, "focus ring on light areas (UI)"),
    ("orange-ink", "white", 3.0, "focused form field border (UI)"),
    ("offwhite", "navy", 4.5, "sidebar name, nav, chips; consent text and Reject button"),
    ("offwhite", nav_hover, 4.5, "nav link on hover/current background"),
    ("steel", "navy", 4.5, "sidebar role / location (mono, small)"),
    ("orange", "navy", 4.5, "chip hover/current, consent 'Privacy note' link"),
    ("orange", "navy", 3.0, "focus ring on navy (UI)"),
    ("navy", "orange", 4.5, "contact Send button, consent Accept button"),
    ("offwhite", "navy", 4.5, "Send button hover"),
    ("navy", "offwhite", 4.5, "Accept button hover"),
    ("navy", "orange", 4.5, "text selection"),
    ("orange", "offwhite", None, "decorative: heading rules, timeline ticks"),
    ("steel", "offwhite", None, "decorative: hairlines, chip outlines, hero frame"),
]

fails = 0
print(f"{'foreground':<12} {'background':<12} {'ratio':>6}  {'min':>4}  result  use")
for fg, bg, need, use in PAIRS:
    f = T.get(fg, fg)
    b = T.get(bg, bg)
    r = ratio(f, b)
    if need is None:
        res = "deco"
    elif r >= need:
        res = "PASS"
    else:
        res, fails = "FAIL", fails + 1
    print(f"{fg:<12} {bg if bg in T else b:<12} {r:6.2f}  {need or '-':>4}  {res:<6}  {use}")
sys.exit(1 if fails else 0)
