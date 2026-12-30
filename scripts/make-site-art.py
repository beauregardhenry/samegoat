#!/usr/bin/env python3
"""Makes the pictures in docs/site/img from the brand art and the App Store screenshots.

    python3 scripts/make-site-art.py

Needs Pillow, and Swift for the QR code. The screenshots come from scripts/take-screenshots.sh and
scripts/take-mac-screenshots.sh; run this again after either changes them.
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/site/img"
SHOTS = ROOT / "docs/app-store/screenshots"
STORE = "https://apps.apple.com/app/apple-store/id6831457082?pt=129715574&ct=site-qr&mt=8"   # as in build-site.py
OUT.mkdir(parents=True, exist_ok=True)


def shot(folder, name, width, out):
    p = Image.open(SHOTS / folder / f"{name}.png").convert("RGB")
    p.resize((width, round(p.height * width / p.width)), Image.LANCZOS).save(OUT / f"{out}.webp", quality=82, method=6)


for name in ["1-kid-chores", "2-kid-rewards", "4-parent-chores", "5-parent-review"]:
    shot("iphone-6.9", name, 600, name[2:])
shot("mac", "3-family-board", 1600, "mac-board")
shot("ipad-13", "3-family-board", 900, "ipad-board")

for goat in ["cheer", "party", "sleep"]:
    shutil.copy(ROOT / f"docs/brand/goat-{goat}.svg", OUT / f"goat-{goat}.svg")

# what a shared link shows: the icon's water, with the wordmark
card = Image.new("RGB", (1200, 630))
draw = ImageDraw.Draw(card)
top, bottom = (0x5C, 0xC4, 0xD3), (0x2C, 0x8C, 0xA0)
for y in range(630):
    t = y / 629
    draw.line([(0, y), (1200, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
mark = Image.open(ROOT / "docs/brand/wordmark-dark.png").convert("RGBA")
mark = mark.resize((1000, round(mark.height * 1000 / mark.width)), Image.LANCZOS)
card.paste(mark, ((1200 - mark.width) // 2, (630 - mark.height) // 2), mark)
card.save(OUT / "share.jpg", quality=86, optimize=True)

swift = f'''import CoreImage
let f = CIFilter(name: "CIQRCodeGenerator", parameters: ["inputMessage": "{STORE}".data(using: .utf8)!, "inputCorrectionLevel": "M"])!
let image = f.outputImage!, r = image.extent, w = Int(r.width)
var px = [UInt8](repeating: 0, count: w * w * 4)
CIContext().render(image, toBitmap: &px, rowBytes: w * 4, bounds: r, format: .RGBA8, colorSpace: CGColorSpaceCreateDeviceRGB())
for y in 0..<w {{ print((0..<w).map {{ px[(y * w + $0) * 4] < 128 ? "1" : "0" }}.joined()) }}'''
rows = subprocess.run(["swift", "-"], input=swift, text=True, capture_output=True, check=True).stdout.split()
dots = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(rows) for x, on in enumerate(row) if on == "1")
(OUT / "qr.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(rows)} {len(rows)}" shape-rendering="crispEdges">'
                            f'<path fill="#fff" d="M0 0h{len(rows)}v{len(rows)}H0z"/><path fill="#17313a" d="{dots}"/></svg>')
print("Made", OUT)
