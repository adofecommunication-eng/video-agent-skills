#!/usr/bin/env python3
"""Affiche « Soirée de la Saint Sylvestre » adaptée en 2 m x 2 m pour impression grand format.

Source : sources/SSS_A3.pdf (visuel A3 du client, image 3508 x 4961 px).
- Le visuel reste entier et net au centre ; les côtés sont prolongés avec le fond du visuel
  (version agrandie, floutée et assombrie), fondue dans les bords.
- Ajout sous la ligne de réservation : « COORDINATION : BENGUIS MANADJA · 07 48 94 93 01 »
  (même police et même or que la ligne de réservation).
- La frise art déco du bas est prolongée sur toute la largeur.
Sortie : rendu/affiche-saint-sylvestre-2x2m.pdf (page 2000 x 2000 mm) + aperçu JPG.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "rendu"
OUT.mkdir(exist_ok=True)
SIZE_MM = 2000
DPI = 100                                        # grand format vu à distance : 100 dpi suffisent
GOLD = (210, 170, 100)


def source():
    tmp = HERE / ".src"
    tmp.mkdir(exist_ok=True)
    subprocess.run(["pdfimages", "-j", str(HERE / "sources" / "SSS_A3.pdf"), str(tmp / "img")], check=True)
    return Image.open(next(tmp.glob("img-000.*"))).convert("RGB")


def main():
    src = source()                                # 3508 x 4961
    sw, sh = src.size
    global BOTTOM
    BOTTOM = src.getpixel((30, 4700))
    CUT = 4775                                    # au-dessus de la frise art déco
    FRIEZE = src.crop((0, 4790, sw, sh))          # frise (période ≈ 219 px)
    S = 5130                                      # côté du carré (pixels source)
    top = src.crop((0, 0, sw, CUT))
    x0 = (S - sw) // 2

    # fond prolongé : les bords du visuel (bande de 60 px) étirés et très floutés -> continuité de couleur
    side = x0 + 160
    c = Image.new("RGB", (S, S), (0, 0, 0))
    left = src.crop((0, 0, 60, CUT)).resize((side, CUT), Image.BILINEAR)
    right = src.crop((sw - 60, 0, sw, CUT)).resize((side, CUT), Image.BILINEAR)
    c.paste(left, (0, 0))
    c.paste(right, (S - side, 0))
    c = c.filter(ImageFilter.GaussianBlur(70))
    c = ImageEnhance.Brightness(c).enhance(0.8)
    # vignettage latéral : les côtés s'assombrissent vers les bords (fond discret, le visuel reste la vedette)
    v = np.asarray(c).astype(np.float32)
    xs = np.abs(np.arange(S) - S / 2) / (S / 2)
    v *= (1 - 0.7 * np.clip((xs - 0.55) / 0.45, 0, 1) ** 1.2)[None, :, None]
    c = Image.fromarray(v.clip(0, 255).astype(np.uint8))
    # visuel net au centre, bords latéraux fondus sur 140 px
    m = np.ones((CUT, sw), np.float32)
    f = 140
    ramp = np.linspace(0, 1, f) ** 1.3
    m[:, :f] *= ramp[None, :]
    m[:, -f:] *= ramp[::-1][None, :]
    c.paste(top, (x0, 0), Image.fromarray((m * 255).astype(np.uint8), "L"))

    # bande noire sous le visuel (prolonge le fond noir du bas)
    d = ImageDraw.Draw(c)
    d.rectangle((0, CUT, S, S), fill=BOTTOM)
    gy0 = CUT - 60                                  # raccord doux avec le noir du visuel
    blend = c.crop((0, gy0, S, CUT))
    ba = np.asarray(blend).astype(np.float32) * np.linspace(1, 0.0, 60)[:, None, None] ** 0.5
    c.paste(Image.fromarray(ba.astype(np.uint8)), (0, gy0))
    c.paste(top.crop((f, gy0, sw - f, CUT)), (x0 + f, gy0))

    # ligne « COORDINATION »
    font_b = ImageFont.truetype(str(HERE / "sources" / "Montserrat.ttf"), 92)
    font_b.set_variation_by_axes([700])
    font_r = ImageFont.truetype(str(HERE / "sources" / "Montserrat.ttf"), 92)
    font_r.set_variation_by_axes([600])
    parts = [("COORDINATION : ", font_b, (255, 255, 255)), ("BENGUIS MANADJA  ·  07 48 94 93 01", font_r, GOLD)]
    widths = [d.textlength(t, font=fo) for t, fo, _ in parts]
    x = (S - sum(widths)) / 2
    ty = CUT + 40
    for (t, fo, col), w in zip(parts, widths):
        d.text((x, ty), t, font=fo, fill=col)
        x += w

    # frise art déco prolongée sur toute la largeur (motif répété, aligné sur le visuel)
    fy = S - FRIEZE.height
    period = 219
    start = x0 - ((x0 // period) + 1) * period
    xx = start
    while xx < S:
        c.paste(FRIEZE.crop((0, 0, min(period * 8, sw), FRIEZE.height)), (xx, fy))
        xx += period * 8
    c.paste(FRIEZE, (x0, fy))

    # mise à l'échelle finale : 2000 mm à 100 dpi
    px = round(SIZE_MM / 25.4 * DPI)
    final = c.resize((px, px), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    final.save(OUT / "affiche-saint-sylvestre-2x2m.pdf", "PDF", resolution=DPI, quality=95)
    final.resize((1600, 1600), Image.LANCZOS).save(OUT / "apercu-affiche-2x2m.jpg", quality=90)
    print("OK", px, "px")


if __name__ == "__main__":
    main()
