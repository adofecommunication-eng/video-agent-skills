"""Flyer Well Christmas, style « Christmas Party » (fond rouge, sujet central, gros titre).

Rendu : rendu/flyer-well-christmas.jpg (2160x2880, 3:4) et rendu/flyer-well-christmas-4x5.jpg (2160x2700).
Lancer depuis ce dossier : python3 flyer.py
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "well-brunch-reel"))
import render as R  # noqa: E402

S = 2                      # mise à l'échelle : maquette en 1080 de large
W, H = 1080 * S, 1440 * S
RED_TOP = (150, 14, 22)
RED_MID = (120, 8, 16)
RED_BOT = (70, 4, 10)
BEIGE = (242, 214, 170)
WHITE = (255, 255, 255)
rnd = random.Random(24)


def s(v):
    return int(round(v * S))


# ------------------------------------------------------------------ fond
def background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = yy / H
    base = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        base[..., c] = np.interp(t, [0, 0.45, 1], [RED_TOP[c], RED_MID[c], RED_BOT[c]])
    # halo lumineux derrière le sujet
    d = np.sqrt(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - s(470)) / (H * 0.32)) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 1.6
    base += glow[..., None] * np.array([95, 30, 20], np.float32)
    # vignette
    v = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
    base *= np.clip(1.15 - v * 0.9, 0.55, 1)[..., None]
    # grain de texture
    noise = np.random.default_rng(3).normal(0, 4, (H, W, 1))
    img = Image.fromarray(np.clip(base + noise, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # bokeh
    bk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(bk)
    for _ in range(46):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.75)
        r = rnd.uniform(s(14), s(60))
        col = rnd.choice([(255, 120, 90), (255, 200, 140), (255, 90, 90)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (rnd.randint(18, 45),))
    img.alpha_composite(bk.filter(ImageFilter.GaussianBlur(s(6))))

    # filigrane : sapins et flocons (bas de l'affiche)
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(wm)
    line = (255, 170, 150, 46)
    for cx, cy, h in [(110, 1180, 170), (985, 1150, 190), (250, 1330, 120), (850, 1335, 130)]:
        tree(d, s(cx), s(cy), s(h), line)
    for cx, cy, r in [(70, 1010, 40), (1010, 980, 46), (540, 1385, 34), (180, 860, 30),
                      (930, 860, 30), (395, 1290, 26), (690, 1290, 26)]:
        flake(d, s(cx), s(cy), s(r), line)
    img.alpha_composite(wm)
    return img


def tree(d, cx, cy, h, col):
    w = s(3)
    for i in range(4):
        top = cy - h + i * h * 0.22
        half = h * (0.16 + i * 0.1)
        bot = top + h * 0.34
        d.line([(cx, top), (cx - half, bot), (cx + half, bot), (cx, top)], fill=col, width=w)
    d.line([(cx, cy), (cx, cy + h * 0.12)], fill=col, width=w * 2)
    star(d, cx, cy - h - s(10), s(10), col)


def flake(d, cx, cy, r, col):
    w = s(3)
    for k in range(6):
        a = math.pi / 3 * k
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (x2, y2)], fill=col, width=w)
        for f in (0.55,):
            bx, by = cx + r * f * math.cos(a), cy + r * f * math.sin(a)
            for da in (0.6, -0.6):
                d.line([(bx, by), (bx + r * 0.3 * math.cos(a + da), by + r * 0.3 * math.sin(a + da))],
                       fill=col, width=w)


def star(d, cx, cy, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


# ------------------------------------------------------------------ branches de sapin
def branch(layer, x0, y0, ang, length):
    d = ImageDraw.Draw(layer)
    steps = int(length / s(6))
    for i in range(steps):
        t = i / steps
        x = x0 + math.cos(ang) * length * t
        y = y0 + math.sin(ang) * length * t
        nl = s(46) * (1 - t * 0.6)
        for side in (-1, 1):
            for j in range(2):
                a = ang + side * (0.9 + rnd.uniform(-0.25, 0.25)) + (0.35 if j else 0) * side
                g = rnd.randint(55, 110)
                col = (12, g, 38, 255) if rnd.random() > 0.15 else (30, 140, 60, 255)
                d.line([(x, y), (x + math.cos(a) * nl, y + math.sin(a) * nl)], fill=col, width=s(2.2))
    d.line([(x0, y0), (x0 + math.cos(ang) * length, y0 + math.sin(ang) * length)],
           fill=(70, 40, 20, 255), width=s(4))


def garlands():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for x0, y0, ang, ln in [(-s(30), s(40), 0.35, s(330)), (-s(30), s(140), 0.05, s(220)),
                            (s(60), -s(30), 1.1, s(170)),
                            (W + s(30), s(40), math.pi - 0.35, s(330)), (W + s(30), s(150), math.pi - 0.05, s(210)),
                            (W - s(60), -s(30), math.pi - 1.1, s(170))]:
        branch(lay, x0, y0, ang, ln)
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(s(8)))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(sh.point(lambda v: v * 0.6))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(shadow, (s(6), s(10)))
    out.alpha_composite(lay)
    # boules de Noël accrochées dans les branches
    boule = Image.open(HERE.parent / "elements" / "boule.png").convert("RGBA")
    for cx, cy, h in [(205, 150, 120), (880, 140, 110)]:
        b = boule.resize((int(boule.width * s(h) / boule.height), s(h)), Image.LANCZOS)
        out.alpha_composite(b, (s(cx) - b.width // 2, s(cy)))
    return out


def confetti(region_h):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(130):
        x = rnd.uniform(0, W)
        y = rnd.uniform(0, region_h)
        if s(300) < x < W - s(300) and y > s(250):
            continue
        col = rnd.choice([(244, 205, 110), (255, 228, 160), (214, 168, 62), (255, 255, 255)])
        if rnd.random() < 0.5:
            r = rnd.uniform(s(1.5), s(3.5))
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (rnd.randint(140, 230),))
        else:
            w, h = rnd.uniform(s(4), s(9)), rnd.uniform(s(8), s(16))
            a = rnd.uniform(0, math.pi)
            pts = [(x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
                   for dx, dy in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]]
            d.polygon(pts, fill=col + (rnd.randint(170, 240),))
    return lay


# ------------------------------------------------------------------ sujet
def subject():
    im = Image.open(HERE.parent / "elements" / "animateur.png").convert("RGBA")
    target_w = s(900)
    im = im.resize((target_w, int(im.height * target_w / im.width)), Image.LANCZOS)
    # léger fondu en bas pour se fondre dans le titre
    a = np.asarray(im.split()[3]).astype(np.float32)
    h = a.shape[0]
    fade = np.clip((h - np.arange(h)) / (h * 0.22), 0, 1) ** 1.3
    im.putalpha(Image.fromarray((a * fade[:, None]).astype(np.uint8)))
    # marge transparente : le halo et l'ombre ne sont pas coupés au bord de l'image
    pad = s(80)
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    im = big
    # liseré lumineux (rim light) pour détacher le t-shirt rouge du fond rouge
    alpha = im.split()[3]
    rim = alpha.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(s(12)))
    glow = Image.new("RGBA", im.size, (255, 214, 150, 0))
    glow.putalpha(rim.point(lambda v: int(v * 0.55)))
    # ombre portée sombre derrière, pour le contraste
    shadow = Image.new("RGBA", im.size, (40, 0, 4, 0))
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(s(30))).point(lambda v: int(v * 0.5)))
    return im, glow, shadow


# ------------------------------------------------------------------ texte
def text(canvas, xy, txt, font, fill, anchor="mm", shadow=True):
    d = ImageDraw.Draw(canvas)
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0], xy[1] + s(4)), txt, font=font, fill=(40, 0, 4, 170), anchor=anchor)
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(5))))
    d.text(xy, txt, font=font, fill=fill, anchor=anchor)


def fit(font_fn, txt, max_w, size):
    while size > 10:
        f = font_fn(size)
        if f.getbbox(txt)[2] - f.getbbox(txt)[0] <= max_w:
            return f
        size -= 2
    return font_fn(size)


def pill(canvas, box, fill, outline=None, radius=None, blur_bg=False):
    x0, y0, x1, y1 = box
    r = radius if radius is not None else (y1 - y0) // 2
    if blur_bg:
        region = canvas.crop(box).filter(ImageFilter.GaussianBlur(s(10)))
        m = Image.new("L", region.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, region.width - 1, region.height - 1), r, fill=255)
        canvas.paste(region, (x0, y0), m)
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=outline, width=s(2) if outline else 0)
    canvas.alpha_composite(lay)


# pictogrammes dessinés (pas d'emoji : rendu net à l'impression)
def ico_pin(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r * 1.35, cx + r, cy + r * 0.65), fill=col)
    d.polygon([(cx - r * 0.82, cy), (cx + r * 0.82, cy), (cx, cy + r * 1.4)], fill=col)
    d.ellipse((cx - r * 0.4, cy - r * 0.75, cx + r * 0.4, cy + r * 0.05), fill=RED_MID)


def ico_cal(d, cx, cy, r, col):
    d.rounded_rectangle((cx - r, cy - r * 0.85, cx + r, cy + r), s(4), outline=col, width=s(3.5))
    d.rectangle((cx - r, cy - r * 0.85, cx + r, cy - r * 0.35), fill=col)
    for dx in (-0.5, 0.5):
        d.line([(cx + r * dx, cy - r * 1.15), (cx + r * dx, cy - r * 0.6)], fill=col, width=s(4))
    for i in range(3):
        for j in range(2):
            x = cx - r * 0.55 + i * r * 0.55
            y = cy + r * 0.05 + j * r * 0.45
            d.rectangle((x - s(3), y - s(3), x + s(3), y + s(3)), fill=col)


def ico_clock(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=s(3.5))
    d.line([(cx, cy), (cx, cy - r * 0.6)], fill=col, width=s(3.5))
    d.line([(cx, cy), (cx + r * 0.45, cy + r * 0.2)], fill=col, width=s(3.5))


def ico_phone(d, cx, cy, r, col):
    d.rounded_rectangle((cx - r * 0.6, cy - r, cx + r * 0.6, cy + r), s(5), outline=col, width=s(3.5))
    d.line([(cx - r * 0.2, cy + r * 0.7), (cx + r * 0.2, cy + r * 0.7)], fill=col, width=s(3))


def white_logo(height):
    lg = R.LOGO
    a = lg.split()[3]
    w = Image.new("RGBA", lg.size, (255, 255, 255, 0))
    w.putalpha(a)
    return w.resize((int(lg.width * height / lg.height), height), Image.LANCZOS)


# ------------------------------------------------------------------ composition
def build():
    c = background()
    c.alpha_composite(confetti(s(700)))

    im, glow, shadow = subject()
    sx, sy = (W - im.width) // 2, s(205) - s(80)
    c.alpha_composite(shadow, (sx, sy + s(10)))
    c.alpha_composite(glow, (sx, sy))
    c.alpha_composite(im, (sx, sy))

    c.alpha_composite(garlands())

    # pastille logo translucide (comme la référence)
    pb = (s(370), s(50), s(710), s(140))
    pill(c, pb, (255, 255, 255, 40), outline=(255, 255, 255, 110), radius=s(14), blur_bg=True)
    lg = white_logo(s(62))
    c.alpha_composite(lg, (s(392), s(64)))
    d = ImageDraw.Draw(c)
    d.text((s(392) + lg.width + s(14), s(80)), "WELLBEING", font=R.helv(s(22), True), fill=WHITE, anchor="lm")
    d.text((s(392) + lg.width + s(14), s(108)), "RESORT", font=R.helv(s(22), True), fill=WHITE, anchor="lm")

    # dégradé sombre derrière la zone texte
    yy = np.arange(H, dtype=np.float32)
    a = np.clip((yy - s(760)) / s(220), 0, 1) * 150
    dark = Image.new("RGBA", (W, H), (60, 0, 6, 0))
    dark.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1).astype(np.uint8)))
    c.alpha_composite(dark)

    # titres
    text(c, (W // 2, s(885)), "WELLBEING RESORT ORGANISE", R.helv(s(30), True), WHITE)
    text(c, (W // 2, s(985)), "WELL CHRISTMAS", fit(R.anton, "WELL CHRISTMAS", s(960), s(170)), WHITE)
    text(c, (W // 2, s(1100)), "LA FÊTE DE NOËL POUR TOUS",
         fit(R.anton, "LA FÊTE DE NOËL POUR TOUS", s(860), s(80)), BEIGE)

    # bandeau entrée gratuite
    eb = (s(330), s(1155), s(750), s(1215))
    gold = R.gradient_fill((eb[2] - eb[0], eb[3] - eb[1]), R.GOLD_STOPS).convert("RGBA")
    m = Image.new("L", gold.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, gold.width - 1, gold.height - 1), gold.height // 2, fill=255)
    gold.putalpha(m)
    c.alpha_composite(gold, eb[:2])
    ImageDraw.Draw(c).text(((eb[0] + eb[2]) // 2, (eb[1] + eb[3]) // 2 + s(1)), "ENTRÉE GRATUITE",
                           font=R.anton(s(38)), fill=(110, 6, 14), anchor="mm")

    # programme (une ligne)
    text(c, (W // 2, s(1250)), "PISCINE  •  JEUX  •  DON DE CADEAUX  •  STANDS  •  TOMBOLA 2000F",
         fit(lambda z: R.helv(z, True), "PISCINE  •  JEUX  •  DON DE CADEAUX  •  STANDS  •  TOMBOLA 2000F",
             s(960), s(27)), WHITE)
    text(c, (W // 2, s(1288)), "Élection de Miss Wellbeing  •  Une nuitée ou un abonnement natation à gagner",
         fit(R.helv, "Élection de Miss Wellbeing  •  Une nuitée ou un abonnement natation à gagner",
             s(960), s(24)), BEIGE)

    # infos pratiques avec pictogrammes
    d = ImageDraw.Draw(c)
    f = R.helv(s(27), True)
    items = [(ico_pin, "Cocody Riviera 3, route M'Badon"), (ico_cal, "24 déc. 2026"), (ico_clock, "10h00 – 18h00")]
    gap, ir = s(40), s(14)
    widths = [ir * 2 + s(12) + d.textlength(t, font=f) for _, t in items]
    x = (W - (sum(widths) + gap * (len(items) - 1))) / 2
    y = s(1345)
    for (ico, t), w in zip(items, widths):
        ico(d, x + ir, y, ir, BEIGE)
        d.text((x + ir * 2 + s(12), y), t, font=f, fill=WHITE, anchor="lm")
        x += w + gap

    # contacts
    f2 = R.helv(s(24), True)
    line = "07 47 79 95 07  /  05 66 92 33 91     Coordination : Benguis Manadja 07 48 94 93 01"
    f2 = fit(lambda z: R.helv(z, True), line, s(900), s(25))
    tw = d.textlength(line, font=f2)
    x = (W - tw - s(36)) / 2
    ico_phone(d, x + s(10), s(1398), s(13), BEIGE)
    d.text((x + s(36), s(1398)), line, font=f2, fill=WHITE, anchor="lm")
    return c.convert("RGB")


if __name__ == "__main__":
    out = HERE / "rendu"
    out.mkdir(exist_ok=True)
    img = build()
    img.save(out / "flyer-well-christmas.jpg", quality=95, subsampling=0, dpi=(300, 300))
    print("ok", img.size)
