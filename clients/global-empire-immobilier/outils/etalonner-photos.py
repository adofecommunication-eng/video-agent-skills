"""Étalonnage « Instagram » des photos de chantier GEI + recadrage 4:5 (1080x1350) + petit logo.
Usage : python3 etalonner-photos.py SORTIE_DIR LOGO photo1.jpg[:ancrage_y] ...
ancrage_y (0-1) = position verticale du recadrage (0 = haut, 0.5 = centre)."""
import sys, os, numpy as np
from PIL import Image, ImageEnhance, ImageFilter

out, logo_path = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
logo = Image.open(logo_path).convert("RGB")

def curve(x, lift=0.04, gain=1.0):
    # courbe en S douce : contraste, noirs légèrement relevés (rendu « film »)
    s = x + 0.75 * x * (1 - x) * (2 * x - 1)
    return np.clip(lift + (1 - lift) * s * gain, 0, 1)

def grade(im):
    a = np.asarray(im).astype(np.float32) / 255
    # 1) exposition auto douce (percentiles)
    lo, hi = np.percentile(a, 1), np.percentile(a, 99.3)
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1)
    # 2) courbe en S + noirs relevés
    a = curve(a)
    # 3) chaleur : ombres légèrement bleutées, hautes lumières dorées (split toning)
    lum = a.mean(2, keepdims=True)
    a += (1 - lum) * np.array([-0.02, 0.0, 0.04]) + lum * np.array([0.06, 0.025, -0.04])
    a = np.clip(a, 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    # 4) vibrance / saturation, contraste local, netteté
    im = ImageEnhance.Color(im).enhance(1.32)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=3))
    return im

def vignette(im, strength=0.22):
    w, h = im.size
    y, x = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]
    v = 1 - strength * np.clip((x**2 + y**2) / 1.6, 0, 1) ** 1.5
    a = np.asarray(im).astype(np.float32) * v[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def crop45(im, ay):
    W, H = 1080, 1350
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - W) // 2
    y = int((im.height - H) * ay)
    return im.crop((x, y, x + W, y + H))

for arg in sys.argv[3:]:
    path, _, ay = arg.partition(":")
    ay = float(ay) if ay else 0.5
    im = Image.open(path).convert("RGB")
    g = vignette(grade(im))
    name = os.path.splitext(os.path.basename(path))[0]
    # pleine résolution, format d'origine (sans logo)
    g.save(os.path.join(out, name + "-etalonnee-HD.jpg"), quality=95)
    # version Instagram 4:5 avec petit logo
    c = crop45(g, ay)
    lw = 150
    lg = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    card = Image.new("RGB", (lg.width + 20, lg.height + 20), "white")
    card.paste(lg, (10, 10))
    mask = Image.new("L", card.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *card.size), 14, fill=255)
    c.paste(card, (1080 - card.width - 36, 1350 - card.height - 36), mask)
    c.save(os.path.join(out, name + "-instagram-1080x1350.jpg"), quality=95)
    print(name)
