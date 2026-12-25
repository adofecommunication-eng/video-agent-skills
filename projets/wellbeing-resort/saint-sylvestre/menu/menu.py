"""Menu de la Saint Sylvestre (A5, 300 dpi) : ajout de la rubrique Garniture et du vin bouché offert.

Le haut (« Menu », « St Sylvestre ») et le décor (boules, confettis, « Bon Appétit ! ») viennent du
fichier d'origine. Le bloc des plats est réécrit avec les polices d'origine (Great Vibes pour les
rubriques, Poppins pour les plats), un peu resserré pour faire tenir la nouvelle rubrique.

Lancer depuis ce dossier : python3 menu.py
Sorties : rendu/menu-st-sylvestre.pdf (A5) et rendu/menu-st-sylvestre.jpg
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources" / "menu-st-sylvestre-v2.pdf"
FONTS = HERE / "fonts"

GOLD = (189, 130, 28)
INK = (21, 21, 21)
CX = 864                                  # axe central du texte d'origine
BAND = (625, 2235)                        # zone des plats remplacée par le décor seul

# tailles mesurées sur l'original, puis réduites pour la place
TITLE = ImageFont.truetype(str(FONTS / "great-vibes-latin-400-normal.woff"), 127 * 0.8)
BODY = ImageFont.truetype(str(FONTS / "poppins-latin-400-normal.woff"), 63.2 * 0.9)
ITAL = ImageFont.truetype(str(FONTS / "poppins-latin-400-italic.woff"), 54.6 * 0.9)
TOP = 645                                 # haut de la première rubrique
TITLE_TO_BASE, PITCH, GAP = 158, 68, 45

# (rubrique, [(texte, style)])
MENU = [
    ("Entrée", [("Macédoine aux jambons", "b"), ("Brochette Caprese", "b")]),
    ("Plat de résistance", [("Tagliatelle aux Gambas", "b"), ("Tajine de poulet", "b"),
                            ("Filet mignon de mérou à la sauce poivrée", "b")]),
    ("Garniture", [("Alloco · Pommes de terre rissolées", "b"),           # nouveau
                   ("Riz aux légumes · Attiéké", "b")]),
    ("Dessert", [("Fondant au chocolat", "b"), ("Salade de fruit aux yaourts", "b")]),
    ("Boisson", [("Eau", "b"), ("Cocktail de bienvenue", "b"), ("(Alcoolisé ou non alcoolisé)", "i"),
                 ("Vin bouché offert", "g")]),                              # nouveau
]


def load():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdftoppm", "-r", "300", "-png", str(SRC), f"{t}/p"], check=True)
        subprocess.run(["pdfimages", "-j", str(SRC), f"{t}/bg"], check=True)
        page = Image.open(next(Path(t).glob("p-*.png"))).convert("RGB")
        bg = Image.open(f"{t}/bg-000.jpg").convert("RGB")
        page.load(); bg.load()
    return page, bg


def build():
    page, bg = load()
    page.paste(bg.crop((0, BAND[0], bg.width, BAND[1])), (0, BAND[0]))
    d = ImageDraw.Draw(page)
    top = TOP
    for title, items in MENU:
        gtop = d.textbbox((0, 0), title, font=TITLE, anchor="ls")[1]   # haut des lettres / ligne de base
        d.text((CX, top - gtop), title, font=TITLE, fill=GOLD, anchor="ms")
        base = top + TITLE_TO_BASE
        for i, (txt, style) in enumerate(items):
            font = ITAL if style == "i" else BODY
            d.text((CX, base), txt, font=font, fill=GOLD if style == "g" else INK, anchor="ms")
            last = base
            base += PITCH if i + 1 < len(items) and items[i + 1][1] != "i" else PITCH - 6
        top = last + GAP
    assert last < BAND[1] - 50, f"le texte touche « Bon Appétit » ({last})"
    return page, last


if __name__ == "__main__":
    out = HERE / "rendu"
    out.mkdir(exist_ok=True)
    img, last = build()
    img.save(out / "menu-st-sylvestre.jpg", quality=95, subsampling=0, dpi=(300, 300))
    img.save(out / "menu-st-sylvestre.pdf", resolution=300.0, quality=95, subsampling=0)
    print("ok", img.size, "dernière ligne", last)
