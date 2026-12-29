"""Menu WBR A3 (fond noir, verso) : mise à jour des prix des boissons.

- Colonne « Vins & Spiritueux » réécrite (Poppins, comme l'original) avec les nouveaux prix
  et les nouvelles références, chaque rubrique triée du plus cher au moins cher.
- Colonne « Nos Boissons » : lignes d'origine déplacées pour le même tri (Jus, Eaux).
Le reste de l'image (titres, pastilles, photos, bouteilles, contacts) est conservé au pixel près.

Lancer depuis ce dossier : python3 menu.py
Sorties : rendu/menu-wbr-a3.pdf (A3 paysage, 300 dpi, 2 pages : boissons + plats) et rendu/menu-wbr-a3.jpg
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources" / "menu-wbr-a3-original.pdf"
FB = str(HERE / "fonts" / "poppins-latin-700-normal.woff")
FR = str(HERE / "fonts" / "poppins-latin-400-normal.woff")
SIZE = 36.5                     # taille mesurée sur l'original (300 dpi)
NAME = ImageFont.truetype(FB, SIZE)
PRICE = ImageFont.truetype(FR, SIZE)
WHITE, DOT = (255, 255, 255), (158, 158, 158)

# ------------------------------------------------------------------ contenu (nouveaux prix)
# Rubriques triées du plus cher au moins cher ; à prix égal, l'ordre d'origine est gardé.
def tri(items, key=lambda it: it[1]):
    return sorted(items, key=key, reverse=True)


VIN_BLANC = tri([
    ("Maison Castel muscat", 12000), ("Calvet Bordeaux moelleux", 12000), ("Monbazillac", 15000),
    ("JP Chenet Ice", 8000), ("Condor sauvignon blanc", 12000), ("Cruse sauvignon blanc", 10000),
    ("Baron d’Arignac demi-sec", 10000), ("Baron d’Arignac blanc moelleux", 7000),
    ("Mouton Cadet", 20000),                                   # nouveau
])
VIN_ROUGE = tri([
    ("Maison Castel cabernet sauvignon", 10000), ("Côtes du Rhône", 12000), ("Calvet grande réserve", 15000),
    ("Calvet cabernet sauvignon", 12000), ("Chemin des papes", 12000), ("Cercle des épicurien", 10000),
    ("Condor Peak rouge", 10000), ("Cruse Bordeaux", 12000), ("Haussmann", 10000), ("Médoc Rousseaux", 10000),
])
CHAMPAGNE = tri([
    ("Moët & Chandon Impérial", 60000),                        # 35.000 -> 60.000
    ("Moët & Chandon Nectar Impérial", 65000),                 # 35.000 -> 65.000
    ("Pierre Grandet demi-sec", 40000),
    ("Nozeco non alcoolisé", 7000),
    ("Trouillard", 80000), ("Veuve Clicquot", 60000), ("Laurent-Perrier", 60000),   # nouveaux
])
# (nom, tournée, bouteille) ; tri sur la bouteille puis la tournée
SPIRITUEUX = tri([
    ("Jack Daniel", 3500, 35000),                              # tournée 4.500 -> 3.500
    ("Bombay", 3000, 30000),
    ("Black Label", 4000, 40000),                              # 5.000/30.000 -> 4.000/40.000
    ("Red Label", 3000, 25000),
    ("Saint James", 4500, 35000),
    ("Baileys", 3500, 30000),
    ("Shot (4 verres)", 3000, None),
], key=lambda it: (it[2] or 0, it[1]))


def fcfa(v):
    return f"{v:,}".replace(",", ".") + "F"


# ------------------------------------------------------------------ géométrie (pixels, 300 dpi)
X0, XR, XT = 132, 1522, 1216           # début des noms, droite des prix, droite de la tournée
TOP, BOTTOM = 287, 2990                # première pastille ; limite au-dessus des bouteilles
PITCH, PILL_TO_BASE, AFTER = 60, 152, 80
PILLS = {"VIN BLANC": (130, 287, 471, 366), "VIN ROUGE": (130, 1012, 478, 1091),
         "CHAMPAGNE": (130, 1872, 513, 1951), "SPIRITUEUX": (130, 2328, 500, 2407)}
LABELS = (1085, 2452, 1530, 2486)      # « TOURNÉE  BOUTEILLE »


def load():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdfimages", "-j", str(SRC), f"{t}/m"], check=True)
        return Image.open(f"{t}/m-000.jpg").convert("RGB")


def dots(d, x0, x1, base):
    y = base - 9.5
    x = x0
    while x <= x1:
        d.ellipse((x - 2.2, y - 2.0, x + 2.2, y + 2.0), fill=DOT)
        x += 11.3


def row(d, base, name, price, tournee=None):
    d.text((X0, base), name, font=NAME, fill=WHITE, anchor="ls")
    end = X0 + d.textlength(name, font=NAME) + 14
    right = XR
    if tournee is not None:
        if price is not None:
            d.text((XR, base), fcfa(price), font=PRICE, fill=WHITE, anchor="rs")
        d.text((XT, base), fcfa(tournee), font=PRICE, fill=WHITE, anchor="rs")
        right = XT
        p = fcfa(tournee)
    else:
        p = fcfa(price)
        d.text((XR, base), p, font=PRICE, fill=WHITE, anchor="rs")
    dots(d, end, right - d.textlength(p, font=PRICE) - 16, base)


def left_column(img, orig):
    d = ImageDraw.Draw(img)
    d.rectangle((100, TOP - 10, 1600, BOTTOM + 25), fill=(0, 0, 0))
    y = TOP
    sections = [("VIN BLANC", VIN_BLANC), ("VIN ROUGE", VIN_ROUGE), ("CHAMPAGNE", CHAMPAGNE),
                ("SPIRITUEUX", SPIRITUEUX)]
    for title, items in sections:
        box = PILLS[title]
        img.paste(orig.crop(box), (box[0], y))
        base = y + PILL_TO_BASE
        if title == "SPIRITUEUX":
            lab = orig.crop(LABELS)
            img.paste(lab, (LABELS[0], y + (LABELS[1] - box[1])))
            base += 60
        for it in items:
            if title == "SPIRITUEUX":
                row(d, base, it[0], it[2], tournee=it[1])
            else:
                row(d, base, it[0], it[1])
            last = base
            base += PITCH
        y = last + AFTER
    assert last <= BOTTOM, f"la colonne déborde sur les bouteilles ({last} > {BOTTOM})"
    return last


def move(img, orig, src, dy, keep=None):
    """Déplace une bande de l'original de dy pixels (fusion « éclaircir » : le fond noir n'efface rien)."""
    strip = orig.crop(src)
    if keep is not None:                     # masque les pixels hors texte (ex. haut des bouteilles)
        a = np.asarray(strip).copy()
        for x0, y0, x1, y1 in keep:
            a[y0 - src[1]:y1 - src[1], x0 - src[0]:x1 - src[0]] = 0
        strip = Image.fromarray(a)
    dst = (src[0], src[1] + dy, src[2], src[3] + dy)
    img.paste(ImageChops.lighter(img.crop(dst), strip), dst[:2])


# (nom, prix) ; deux sous-colonnes de 5 lignes, lues colonne par colonne
BIERES = tri([
    ("Heineken", 1000), ("Guinness", 1500),                    # Guinness 1.000 -> 1.500
    ("Malta", 1000), ("Desperados", 1000), ("Doppel", 1000),
    ("Bock", 1000), ("Chill", 1000), ("Beaufort", 1000), ("Racine", 1000),
    ("Budweiser", 1500),                                       # nouveau
])
BEER_FONT = ImageFont.truetype(FB, 35.4)       # taille mesurée dans « Nos Boissons »
BEER_PRICE = ImageFont.truetype(FR, 35.4)
BEER_COLS = [(1787, 2430), (2531, 3175)]       # (début du nom, droite du prix)
BEER_BASES = [520, 587, 655, 722, 789]


def bieres(img):
    d = ImageDraw.Draw(img)
    d.rectangle((1770, 478, 3200, 808), fill=(0, 0, 0))
    for i, (name, price) in enumerate(BIERES):
        x0, xr = BEER_COLS[i // 5]
        base = BEER_BASES[i % 5]
        p = fcfa(price)
        d.text((x0, base), name, font=BEER_FONT, fill=WHITE, anchor="ls")
        d.text((xr, base), p, font=BEER_PRICE, fill=WHITE, anchor="rs")
        dots(d, x0 + d.textlength(name, font=BEER_FONT) + 14, xr - d.textlength(p, font=BEER_PRICE) - 16, base)


def middle_column(img, orig):
    bieres(img)
    d = ImageDraw.Draw(img)
    # JUS : « Pressa (le verre) » 1.000F passe avant « Jus nature » 500F
    d.rectangle((1770, 1458, 3200, 1640), fill=(0, 0, 0))
    move(img, orig, (1770, 1568, 3200, 1632), -111)       # Pressa : ligne de base 1611 -> 1500
    move(img, orig, (1770, 1462, 3200, 1556), +67)        # Jus nature + détail : 1500 -> 1567
    # EAUX : « Celeste 1 L » 1.000F passe avant « Celeste 0,5 L » 500F
    d.rectangle((1770, 3012, 3200, 3124), fill=(0, 0, 0))
    d.rectangle((1770, 3124, 2000, 3142), fill=(0, 0, 0))
    d.rectangle((2990, 3124, 3200, 3142), fill=(0, 0, 0))
    bottle_zone = [(2000, 3124, 2990, 3142)]
    move(img, orig, (1770, 3080, 3200, 3142), -67, keep=bottle_zone)
    move(img, orig, (1770, 3012, 3200, 3077), +67, keep=[(2000, 3124, 2990, 3144)])


def main():
    orig = load()
    img = orig.copy()
    last = left_column(img, orig)
    middle_column(img, orig)
    out = HERE / "rendu"
    out.mkdir(exist_ok=True)
    img.save(out / "menu-wbr-a3.jpg", quality=95, subsampling=0, dpi=(300, 300))
    # PDF d'impression : verso (boissons) + recto (plats, page 2 du menu final du client)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdfimages", "-f", "2", "-l", "2", "-j", str(HERE / "sources" / "menu-wbr-final-2-pages.pdf"),
                        f"{t}/r"], check=True)
        plats = Image.open(sorted(Path(t).glob("r-*.jpg"))[0]).convert("RGB")
        plats.load()
    img.save(out / "menu-wbr-a3.pdf", resolution=300.0, quality=95, subsampling=0,
             save_all=True, append_images=[plats])
    print("ok", img.size, "dernière ligne à", last)


if __name__ == "__main__":
    main()
