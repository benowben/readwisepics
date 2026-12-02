#!/usr/bin/env python3
"""SVG/PNG -> лёгкая квадратная обложка 400x400 PNG (палитра без дизеринга).

  python3 -I png_shrink.py cover.svg out.png [--colors 24] [--size 400]

SVG рендерится через rsvg-convert (если нет — через cairosvg). Палитра режется
до реально используемых цветов, чтобы файл весил единицы КБ.
"""
import argparse, io, shutil, subprocess, sys, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from PIL import Image

def render(src, size):
    if src.lower().endswith(".svg"):
        if shutil.which("rsvg-convert"):
            png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), src],
                                 check=True, capture_output=True).stdout
        else:
            import cairosvg  # pip install cairosvg --break-system-packages
            png = cairosvg.svg2png(url=src, output_width=size, output_height=size)
        return Image.open(io.BytesIO(png)).convert("RGB")
    return Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--colors", type=int, default=24)
    ap.add_argument("--size", type=int, default=400)
    a = ap.parse_args()
    im = render(a.src, a.size)
    q = im.quantize(colors=a.colors, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
    used = sorted({i for i in q.getdata()})
    remap = {o: n for n, o in enumerate(used)}
    pal = q.getpalette()[: 3 * 256]
    q2 = Image.new("P", q.size)
    q2.putdata([remap[i] for i in q.getdata()])
    q2.putpalette(sum((pal[3 * o: 3 * o + 3] for o in used), []))
    q2.save(a.out, optimize=True)
    import os
    print(f"{a.out}: {a.size}x{a.size}, {len(used)} цветов, {os.path.getsize(a.out)} байт")

if __name__ == "__main__":
    main()
