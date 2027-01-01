#!/usr/bin/env python3
"""Draws the App Store header and search-results pictures: the goat family in one boat.

    python3 scripts/make-store-art.py

Writes docs/app-store/header.png (3840 x 1646, for Header) and docs/app-store/search-results.png
(3840 x 2560, for Search Results). Neither has words, so one of each does for every language.
Apple shows only the middle of each for sure (1646 x 661 of the header, 2168 x 1030 of the search
picture), so the boat and all three goats sit inside that. Pass --guides to draw those boxes for
checking; don't upload pictures made that way. Rendering uses scripts/render-icons.swift, like the
app icons, and the goats are drawn the same way as the one in docs/brand/icon-light.svg.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/app-store"
GUIDES = "--guides" in sys.argv

TEAL, SEA, DEEP = "#5CC4D3", "#2C8CA0", "#1D6F80"
CORAL, RIM, GOLD, BROWN = "#E8604C", "#C9483A", "#F5B82E", "#8C5A1E"
BLUSH, MUZZLE, NOSE, INK = "#F8C1B6", "#F6D9CF", "#8A3B2E", "#2B2B2B"


def goat(x, y, s, eyes="wink", hat=False, horns=1.0):
    """A goat's head in the icon's own units (about 92 wide and 100 tall before s), chin down."""
    h = horns
    face = {
        "wink": f'<path d="M-19 -5 Q-13 -11 -7 -5" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
                f'<circle cx="13" cy="-5" r="6" fill="{INK}"/><circle cx="15" cy="-7" r="2" fill="#fff"/>',
        "open": f'<circle cx="-13" cy="-5" r="6" fill="{INK}"/><circle cx="-11" cy="-7" r="2" fill="#fff"/>'
                f'<circle cx="13" cy="-5" r="6" fill="{INK}"/><circle cx="15" cy="-7" r="2" fill="#fff"/>',
        "happy": f'<path d="M-19 -4 Q-13 -11 -7 -4" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
                 f'<path d="M7 -4 Q13 -11 19 -4" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
    }[eyes]
    party = ""
    if hat:
        party = (f'<g transform="translate(6,-44) rotate(14)"><path d="M-15 0 L0 -40 L15 0 Z" fill="{GOLD}"/>'
                 f'<path d="M-10 -12 L10 -12 M-6 -24 L6 -24" stroke="{CORAL}" stroke-width="5" stroke-linecap="round"/>'
                 f'<circle cx="0" cy="-41" r="6" fill="{CORAL}"/></g>')
    return f"""<g transform="translate({x},{y}) scale({s})">
  <path d="M-20 -36 Q{-30*h} {-36-24*h} {-20-26*h} {-36-26*h}" stroke="{BROWN}" stroke-width="9" fill="none" stroke-linecap="round"/>
  <path d="M20 -36 Q{30*h} {-36-24*h} {20+26*h} {-36-26*h}" stroke="{BROWN}" stroke-width="9" fill="none" stroke-linecap="round"/>
  <ellipse cx="-40" cy="-10" rx="21" ry="10" transform="rotate(34 -40 -10)" fill="#fff"/>
  <ellipse cx="41" cy="-16" rx="21" ry="10" transform="rotate(-8 41 -16)" fill="#fff"/>
  <ellipse cx="-41" cy="-9" rx="12" ry="4.5" transform="rotate(34 -41 -9)" fill="{BLUSH}"/>
  <ellipse cx="42" cy="-16" rx="12" ry="4.5" transform="rotate(-8 42 -16)" fill="{BLUSH}"/>
  <path d="M-30 -20 Q-32 -42 0 -42 Q32 -42 30 -20 L24 22 Q18 40 0 40 Q-18 40 -24 22 Z" fill="#fff"/>
  <path d="M-10 -40 Q-6 -50 0 -42 Q6 -51 10 -40 Z" fill="#fff"/>
  <circle cx="-20" cy="9" r="5.5" fill="{BLUSH}"/><circle cx="20" cy="9" r="5.5" fill="{BLUSH}"/>
  <ellipse cx="0" cy="24" rx="18" ry="12" fill="{MUZZLE}"/>
  <circle cx="-6" cy="21" r="2.5" fill="{NOSE}"/><circle cx="6" cy="21" r="2.5" fill="{NOSE}"/>
  {face}{party}
</g>"""


def coin(x, y, r):
    """A gold point, like the ones kids earn in the app."""
    pts = []
    for i in range(10):
        import math
        a = -math.pi / 2 + i * math.pi / 5
        rr = r * (0.55 if i % 2 == 0 else 0.24)
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GOLD}"/><circle cx="{x}" cy="{y}" r="{r*0.8:.1f}" fill="none" '
            f'stroke="#FFD66B" stroke-width="{r*0.09:.1f}"/><polygon points="{" ".join(pts)}" fill="#fff"/>')


def family(cx, cy, s):
    """The boat with a parent goat between two kids, centred on (cx, cy); about 312 x 150 units."""
    hull = (f'<path d="M-150 20 Q0 44 150 20 L112 75 Q0 88 -112 75 Z" fill="{CORAL}" stroke="{CORAL}" '
            f'stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-153 19 Q0 45 153 19" stroke="{RIM}" stroke-width="9" fill="none" stroke-linecap="round"/>'
            f'<path d="M-128 46 Q0 66 128 46" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>')
    crew = (goat(-88, 6, 0.62, eyes="open", hat=True, horns=0.55)
            + goat(90, 6, 0.62, eyes="happy", horns=0.55)
            + goat(0, 0, 1.0, eyes="wink"))
    bits = "".join(coin(x, y, r) for x, y, r in
                   [(-150, -52, 13), (-58, -92, 11), (58, -100, 12), (150, -60, 14), (0, -125, 10)])
    confetti = "".join(
        f'<rect x="{x}" y="{y}" width="9" height="9" rx="2" fill="{c}" transform="rotate({a} {x+4} {y+4})"/>'
        for x, y, c, a in [(-118, -104, CORAL, 20), (110, -118, TEAL, -25), (-24, -108, GOLD, 40),
                           (32, -74, CORAL, -10), (-180, -14, TEAL, 30), (176, -20, GOLD, -35)])
    return f'<g transform="translate({cx},{cy}) scale({s}) translate(0,-11)">{bits}{confetti}{crew}{hull}</g>'


def waves(x0, x1, y, amp, step, width, opacity):
    n = int((x1 - x0) / step) + 2
    d = f"M{x0} {y} q{step/2:.1f} {-amp:.1f} {step:.1f} 0" + f" t{step:.1f} 0" * n
    return (f'<path d="{d}" stroke="#fff" stroke-opacity="{opacity}" stroke-width="{width}" fill="none" '
            f'stroke-linecap="round"/>')


def cloud(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="#fff" fill-opacity="0.92">'
            '<circle cx="0" cy="0" r="60"/><circle cx="70" cy="-28" r="78"/><circle cx="150" cy="4" r="56"/>'
            '<rect x="0" y="0" width="150" height="60" rx="30"/></g>')


def gull(x, y, s):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0 0 q16 -14 32 0 q16 -14 32 0" stroke="{DEEP}" '
            f'stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def home(x, y, s):
    """A little island with a house on it, far off on the left: where the family's chores are."""
    return f"""<g transform="translate({x},{y}) scale({s})">
  <ellipse cx="0" cy="8" rx="300" ry="42" fill="#4E9E5E"/>
  <path d="M-260 10 Q-150 -70 0 -60 Q170 -52 260 10 Z" fill="#6BBF7A"/>
  <rect x="-70" y="-150" width="150" height="110" fill="#FFF4E0"/>
  <path d="M-92 -146 L5 -226 L102 -146 Z" fill="{CORAL}"/>
  <rect x="-10" y="-100" width="40" height="60" rx="6" fill="{BROWN}"/>
  <rect x="-52" y="-128" width="32" height="30" rx="4" fill="{TEAL}"/><rect x="40" y="-128" width="30" height="30" rx="4" fill="{TEAL}"/>
  <rect x="150" y="-110" width="18" height="80" fill="{BROWN}"/>
  <circle cx="159" cy="-140" r="58" fill="#4E9E5E"/><circle cx="130" cy="-112" r="40" fill="#5DAE6B"/>
</g>"""


def scene(w, h, safe, horizon, boat_y, boat_s):
    sx, sy, sw, sh = safe
    cx = w / 2
    sky = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4DB8C9"/>'
           f'<stop offset="1" stop-color="#CFF1F3"/></linearGradient>'
           f'<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3FAEBF"/>'
           f'<stop offset="0.45" stop-color="{SEA}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
           f'<radialGradient id="glow"><stop offset="0" stop-color="#FFE9A8" stop-opacity="0.9"/>'
           f'<stop offset="1" stop-color="#FFE9A8" stop-opacity="0"/></radialGradient>')
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             f"<defs>{sky}</defs>",
             f'<rect width="{w}" height="{horizon}" fill="url(#sky)"/>',
             f'<circle cx="{w*0.83:.0f}" cy="{horizon-150}" r="520" fill="url(#glow)"/>',
             f'<circle cx="{w*0.83:.0f}" cy="{horizon-150}" r="170" fill="{GOLD}"/>',
             cloud(w * 0.1, horizon * 0.28, 1.5), cloud(w * 0.6, horizon * 0.2, 1.1), cloud(w * 0.9, horizon * 0.5, 0.9),
             cloud(w * 0.33, horizon * 0.6, 0.7),
             gull(w * 0.22, horizon * 0.45, 1.4), gull(w * 0.27, horizon * 0.38, 1.0), gull(w * 0.75, horizon * 0.32, 1.2),
             f'<rect y="{horizon}" width="{w}" height="{h-horizon}" fill="url(#sea)"/>',
             home(w * 0.12, horizon + 18, 1.1)]
    # Rows of waves, fainter and finer toward the horizon.
    y, k = horizon + 40, 0
    while y < h + 40:
        t = (y - horizon) / (h - horizon)
        step = 60 + 160 * t
        parts.append(waves(-step * (k % 2) / 2 - 40, w + 40, y, step * 0.35, step, 3 + 9 * t, 0.18 + 0.32 * t))
        y += 46 + 120 * t
        k += 1
    parts.append(family(cx, boat_y, boat_s))
    # Water in front of the hull, so the boat sits in it.
    fy = boat_y + (75 - 11) * boat_s
    parts.append(waves(cx - 190 * boat_s, cx + 190 * boat_s, fy - 6 * boat_s, 7 * boat_s, 40 * boat_s, 5 * boat_s, 0.95))
    parts.append(waves(cx - 150 * boat_s, cx + 150 * boat_s, fy + 12 * boat_s, 6 * boat_s, 36 * boat_s, 4 * boat_s, 0.6))
    if GUIDES:
        parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="none" stroke="#f0f" stroke-width="8"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def render(name, svg, w, h):
    src = ROOT / "build" / f"{name}.svg"
    src.parent.mkdir(exist_ok=True)
    src.write_text(svg)
    out = OUT / f"{name}{'-guides' if GUIDES else ''}.png"
    subprocess.run(["swift", str(ROOT / "scripts/render-icons.swift"), str(src), str(out), f"{w}x{h}", "opaque"],
                   check=True)
    print(f"Wrote {out.relative_to(ROOT)}")


# Header: 3840 x 1646, always-visible middle 1646 x 661 at (1097, 493).
render("header", scene(3840, 1646, (1097, 493, 1646, 661), horizon=760, boat_y=840, boat_s=3.7), 3840, 1646)
# Search results: 3840 x 2560 (3:2), always-visible middle 2168 x 1030 at (836, 765).
render("search-results", scene(3840, 2560, (836, 765, 2168, 1030), horizon=1180, boat_y=1290, boat_s=5.4), 3840, 2560)
