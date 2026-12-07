#!/usr/bin/env python3
"""Tickets « Soirée de la Saint Sylvestre » (Wellbeing Resort) : PASS SOLO et PASS COUPLE.

Même construction que les tickets de référence du client (souche à gauche + partie principale avec photo,
titre et bandeau d'infos), habillage repris du flyer de l'événement (noir, or, feux d'artifice).
Informations : uniquement celles du flyer (jeudi 31 déc. 2026, 22h – 3h, Cocody Riviera 3, route M'Badon,
solo 35.000 F, couple 50.000 F, 1er cocktail offert, places limitées à 100 personnes).
Format : 200 x 70,5 mm (proportions des références), 4000 x 1410 px soit ~508 dpi pour l'impression.
Usage : python3 tickets.py -> rendu/ticket-solo.png, rendu/ticket-couple.png, rendu/tickets-saint-sylvestre.pdf
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "well-brunch-reel"))
import render as R  # noqa: E402  (Anton, Helvetica, dégradé or, logo WBR)

OUT = HERE / "rendu"
OUT.mkdir(exist_ok=True)
W, H = 4000, 1410
STUB = 960                         # largeur de la souche
DPI = round(W / (200 / 25.4))      # 200 mm de large
CREAM = (251, 244, 232)
INK = (24, 20, 16)
WHITE = (255, 255, 255)
GOLD_STOPS = [(0.0, (255, 236, 168)), (0.45, (232, 186, 80)), (0.75, (176, 126, 34)), (1.0, (246, 214, 128))]
THEMES = {
    "solo": {"label": "SOLO", "prix": "35.000", "band": "gold", "accent": (176, 126, 34)},
    "couple": {"label": "COUPLE", "prix": "50.000", "band": "black", "accent": (22, 20, 18)},
}

A = R.anton
HB = lambda s: R.helv(s, bold=True)   # noqa: E731
HR = lambda s: R.helv(s, bold=False)  # noqa: E731
FLYER = Image.open(HERE / "sources" / "flyer-saint-sylvestre.webp").convert("RGB")


def grad(size, stops=GOLD_STOPS, horizontal=False):
    w, h = size
    n = w if horizontal else h
    xs = np.linspace(0, 1, n)
    col = np.stack([np.interp(xs, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
    arr = np.repeat(col[None, :, :], h, 0) if horizontal else np.repeat(col[:, None, :], w, 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def text(t, font, fill=WHITE, gold=False, tracking=0, shadow=False):
    """Calque de texte net (sans marge), doré si demandé."""
    lay = R.text_layer(t, font, fill=fill, shadow=False, tracking=tracking)
    lay = lay.crop(lay.getbbox())
    if gold:
        g = grad(lay.size)
        g.putalpha(lay.getchannel("A"))
        lay = g
    if shadow:
        pad = 40
        out = Image.new("RGBA", (lay.width + 2 * pad, lay.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        sh.putalpha(lay.getchannel("A").point(lambda v: v * 200 // 255))
        out.alpha_composite(sh, (pad + 6, pad + 10))
        out = out.filter(ImageFilter.GaussianBlur(12))
        out.alpha_composite(lay, (pad, pad))
        return out
    return lay


def gold_outline(lay, width=6, color=(70, 46, 8)):
    a = lay.getchannel("A").filter(ImageFilter.MaxFilter(width * 2 + 1))
    out = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", lay.size, color + (255,)), (0, 0), a)
    out.alpha_composite(lay)
    return out


def put(c, lay, x, y, anchor="mm"):
    dx = {"l": 0, "m": lay.width / 2, "r": lay.width}[anchor[0]]
    dy = {"t": 0, "m": lay.height / 2, "b": lay.height}[anchor[1]]
    c.alpha_composite(lay, (int(x - dx), int(y - dy)))


def rrect(size, r, fill):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=r, fill=fill)
    return im


def pill(size, r, kind):
    """Pastille dorée (dégradé + liseré) ou rouge profond."""
    w, h = size
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    if kind == "gold":
        base = grad(size)
        hl = Image.new("RGBA", size, (255, 255, 255, 0))
        ImageDraw.Draw(hl).rounded_rectangle((8, 6, w - 9, h // 2), radius=r, fill=(255, 255, 255, 60))
        base.alpha_composite(hl)
    else:
        base = grad(size, [(0, (178, 22, 30)), (1, (110, 6, 14))])
    if kind == "black":
        base = grad(size, [(0, (44, 40, 36)), (1, (10, 9, 8))])
        ImageDraw.Draw(base).rounded_rectangle((3, 3, w - 4, h - 4), radius=r, outline=(214, 170, 70, 255), width=5)
    base.putalpha(m)
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", size, (0, 0, 0, 110)), (34, 40), m)
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    sh.alpha_composite(base, (30, 30))
    return sh


def logo_white(height):
    lg = R.LOGO.copy()
    lg.paste(Image.new("RGBA", lg.size, WHITE + (255,)), (0, 0), lg.getchannel("A"))
    lg = lg.crop(lg.getbbox())
    return lg.resize((int(lg.width * height / lg.height), height), Image.LANCZOS)


def logo_gold(height):
    lg = R.LOGO.copy().convert("RGBA")
    lg = lg.crop(lg.getbbox())
    return lg.resize((int(lg.width * height / lg.height), height), Image.LANCZOS)


# ---------------------------------------------------------------- partie principale (photo du flyer)
def main_background(theme):
    mw = W - STUB
    # la scène du toast (personnes + table), cadrée au format de la partie principale
    ph = FLYER.crop((0, 705, 1240, 705 + int(1240 * H / mw)))
    ph = ph.resize((mw, H), Image.LANCZOS)
    ph = ph.filter(ImageFilter.UnsharpMask(radius=3, percent=70, threshold=2))
    ph = ImageEnhance.Brightness(ph).enhance(0.9)
    c = ph.convert("RGBA")
    # feux d'artifice du flyer, en éclairage (mode écran) dans les coins hauts
    for box, pos, scale in [((0, 215, 330, 560), (0, 0), 1.7), ((880, 0, 1240, 330), (mw - 612, 0), 1.7)]:
        fw = FLYER.crop(box)
        fw = fw.resize((int(fw.width * scale), int(fw.height * scale)), Image.LANCZOS)
        base = c.crop((pos[0], pos[1], pos[0] + fw.width, pos[1] + fw.height)).convert("RGB")
        a = np.linspace(1, 0, fw.height)[:, None] ** 0.8 * np.ones((1, fw.width))
        if pos[0] == 0:
            a *= np.linspace(1, 0.2, fw.width)[None, :]
        else:
            a *= np.linspace(0.2, 1, fw.width)[None, :]
        scr = ImageChops.screen(base, fw)
        blend = Image.composite(scr, base, Image.fromarray((a * 255).astype(np.uint8)))
        c.paste(blend, pos)
    # voile sombre en haut (titre lisible) et bandeau d'infos en bas
    arr = np.zeros((H, mw, 4), np.uint8)
    y = np.linspace(0, 1, H)[:, None]
    top = np.clip(1 - y / 0.62, 0, 1) ** 1.3 * 175
    arr[..., 3] = top.astype(np.uint8)
    c.alpha_composite(Image.fromarray(arr, "RGBA"))
    band_top = 1010
    if theme["band"] == "gold":
        band = grad((mw, H - band_top), [(0, (232, 190, 92)), (1, (250, 222, 140))])
    else:
        band = grad((mw, H - band_top), [(0, (22, 20, 18)), (1, (6, 6, 6))])
    fade = np.clip(np.linspace(0, 1, H - band_top) / 0.28, 0, 1) ** 1.2
    band.putalpha(Image.fromarray(np.repeat((fade[:, None] * 255).astype(np.uint8), mw, 1), "L"))
    c.alpha_composite(band, (0, band_top))
    if theme["band"] != "gold":
        # confettis au-dessus des infos (bas de la photo + haut du bandeau), pas derrière les textes : lisibilité
        confetti(c, 760, band_top + 90, seed=7, n=230)
        for xa, xb in [(0, 40), (mw - 40, mw)]:
            confetti(c, band_top + 90, H, seed=xa + 3, n=25, x0=xa, x1=xb)
    return c


def confetti(c, y0, y1, seed=1, n=200, x0=0, x1=None):
    """Confettis festifs (or, blanc, rouge, champagne) et serpentins dorés, sur fond noir."""
    r = np.random.default_rng(seed)
    x1 = x1 or c.width
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cols = [(240, 196, 92), (255, 226, 150), (255, 255, 255), (214, 40, 48), (196, 150, 60), (250, 240, 210)]
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        col = cols[int(r.integers(0, len(cols)))] + (int(r.uniform(150, 235)),)
        kind = r.random()
        if kind < 0.55:                          # rectangle qui tourne
            w, h, a = r.uniform(8, 18), r.uniform(18, 34), r.uniform(0, np.pi)
            pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
            d.polygon([(x + px * np.cos(a) - py * np.sin(a), y + px * np.sin(a) + py * np.cos(a)) for px, py in pts],
                      fill=col)
        elif kind < 0.85:                        # rond
            rr = r.uniform(4, 9)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
        else:                                    # serpentin
            amp, ln, ph = r.uniform(6, 12), r.uniform(60, 120), r.uniform(0, 6)
            pts = [(x + t, y + amp * np.sin(ph + t / 10)) for t in np.linspace(0, ln, 20)]
            d.line(pts, fill=(232, 186, 80, 220), width=5)
    c.alpha_composite(lay)


def title_block():
    t1 = text("SOIRÉE DE LA", HB(70), fill=WHITE, tracking=18, shadow=True)
    t2 = gold_outline(text("SAINT", A(290), gold=True, tracking=6), 5)
    t3 = gold_outline(text("SYLVESTRE", A(290), gold=True, tracking=6), 5)
    return t1, t2, t3


def build(kind):
    th = THEMES[kind]
    gold_band = th["band"] == "gold"
    ink = INK if gold_band else WHITE
    c = Image.new("RGBA", (W, H), CREAM + (255,))

    # ---------------- souche
    p = pill((780, 160), 46, "gold" if gold_band else "black")
    put(c, p, STUB / 2, 170)
    put(c, text("SOUCHE", A(112), fill=INK if gold_band else WHITE, tracking=4), STUB / 2, 168)
    put(c, text("SOIRÉE DE LA", HB(40), fill=th["accent"], tracking=10), STUB / 2, 330)
    put(c, gold_outline(text("SAINT", A(150), gold=True, tracking=4), 3), STUB / 2, 445)
    put(c, gold_outline(text("SYLVESTRE", A(150), gold=True, tracking=4), 3), STUB / 2, 605)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((74, 720, STUB - 74, 900), radius=56, outline=th["accent"] + (255,), width=7)
    put(c, text("N°", A(110), fill=th["accent"]), 120, 812, "lm")
    for x in range(248, STUB - 120, 26):
        d.ellipse((x, 850, x + 9, 859), fill=th["accent"] + (255,))
    put(c, text(f"PASS {th['label']} : {th['prix']}", A(92), fill=INK, tracking=2), STUB / 2, 1010)
    put(c, text("FCFA", A(46), fill=INK, tracking=2), STUB / 2, 1088)
    put(c, text("JEUDI 31 DÉC. 2026  ·  22H – 3H", HB(36), fill=INK, tracking=2), STUB / 2, 1180)
    d.line((150, 1240, STUB - 150, 1240), fill=th["accent"] + (255,), width=4)
    put(c, text("1er COCKTAIL OFFERT", HB(40), fill=th["accent"], tracking=6), STUB / 2, 1300)

    # perforation
    for y in range(0, H, 30):
        d.line((STUB + 2, y, STUB + 2, y + 14), fill=(120, 110, 96, 255), width=4)

    # ---------------- partie principale
    m = main_background(th)
    put(m, logo_white(210), 200, 150)
    t1, t2, t3 = title_block()
    cx = (W - STUB) * 0.58
    put(m, t1, cx, 150)
    put(m, t2, cx, 400)
    put(m, t3, cx, 690)
    # pastille du pass
    pp = pill((840, 160), 24, "red" if gold_band else "gold")
    put(m, pp, 470, 1262)
    put(m, text(f"PASS {th['label']} : {th['prix']}F", A(90), fill=INK if not gold_band else WHITE, tracking=2),
        470, 1258)

    # bloc date · lieu · horaires · places
    x0 = 960
    put(m, text("JEUDI", HB(62), fill=ink, tracking=2), x0, 1125, "lm")
    put(m, text("31", A(200), fill=ink), x0, 1272, "lm")
    put(m, text("DÉC.", A(88), fill=ink), x0 + 192, 1218, "lm")
    put(m, text("2026", A(88), fill=ink), x0 + 192, 1320, "lm")
    dm = ImageDraw.Draw(m)
    for sx in (1430, 2150, 2540):
        dm.line((sx, 1100, sx, 1380), fill=ink + (200,), width=5)
    put(m, text("WELLBEING RESORT", A(80), fill=ink, tracking=2), 1790, 1150)
    put(m, text("COCODY RIVIERA 3,", HB(40), fill=ink, tracking=1), 1790, 1258)
    put(m, text("ROUTE M'BADON", HB(40), fill=ink, tracking=1), 1790, 1318)
    put(m, text("22H00", A(104), fill=ink, tracking=2), 2345, 1162)
    dm.line((2265, 1242, 2425, 1242), fill=ink + (255,), width=6)
    put(m, text("03H00", A(104), fill=ink, tracking=2), 2345, 1320)
    put(m, text("PLACES LIMITÉES", HB(38), fill=ink, tracking=3), 2785, 1185)
    put(m, text("100", A(110), fill=ink), 2785, 1275)
    put(m, text("PERSONNES", HB(34), fill=ink, tracking=6), 2785, 1350)

    c.alpha_composite(m, (STUB + 8, 0))
    # liseré de coupe discret
    ImageDraw.Draw(c).rectangle((0, 0, W - 1, H - 1), outline=(200, 186, 160, 255), width=3)
    return c.convert("RGB")


def main():
    pages = []
    for kind in ("solo", "couple"):
        im = build(kind)
        im.save(OUT / f"ticket-{kind}.png", dpi=(DPI, DPI))
        pages.append(im)
    pages[0].save(OUT / "tickets-saint-sylvestre.pdf", save_all=True, append_images=pages[1:], resolution=DPI)
    print("OK", DPI, "dpi")


if __name__ == "__main__":
    main()
