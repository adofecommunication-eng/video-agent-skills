"""Recoupe en 25 s de la vidéo « 31 Déc Wbr » (Bana Capitale, Saint Sylvestre) : 16:9, export 4K.

  0 – 3 s    membres de Bana Capitale face caméra + gros texte : 31 DÉC / BANA CAPITALE EN LIVE / COUPLE 50 000F
  3 – 12,6 s leur invitation (son direct, synchro labiale)
 12,6 – 15 s « Concert live » puis orchestre rumba live
 15 – 25 s  dîner, feu d'artifice, numéros de réservation, affiche finale

Usage : python3 montage.py "<chemin de la vidéo source .mov>"
La source (180 Mo) n'est pas versionnée. Sortie : rendu/saint-sylvestre-bana-capitale-25s-4k.mp4
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "well-brunch-reel"))
import render as R  # noqa: E402

W, H, FPS = 3840, 2160, 30

# (début, fin dans la source, zoom de départ, zoom de fin, décalage vertical du cadrage)
SEGMENTS = [
    (22.62, 25.62, 1.00, 1.06, 0.0),     # accroche : face caméra, léger travelling avant
    (25.62, 31.62, 1.00, 1.00, 0.0),     # invitation, plan large
    (31.62, 35.20, 1.15, 1.15, -0.06),   # invitation, plan serré (coupe sur une respiration)
    (20.95, 22.00, 1.00, 1.00, 0.0),     # « CONCERT LIVE »
    (66.57, 67.94, 1.00, 1.00, 0.0),     # orchestre rumba live
    (65.45, 66.50, 1.00, 1.00, 0.0),     # dîner
    (70.10, 71.20, 1.00, 1.00, 0.0),     # feu d'artifice
    (74.00, 76.85, 1.00, 1.00, 0.0),     # réservation au … (numéros, carton déjà affiché)
    (88.15, 93.13, 1.00, 1.00, 0.0),     # affiche finale
]
TOTAL = 25.0
HOOK = 3.0

GOLD_STOPS = R.GOLD_STOPS
RED = (196, 18, 28)


# ------------------------------------------------------------------ textes de l'accroche
def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def slam(layer, img, cx, cy, p):
    """Arrivée « slam » : l'élément tombe de 1,35x à 1x avec un fondu."""
    if p <= 0:
        return
    e = ease(p)
    s = 1.35 - 0.35 * e
    w, h = int(img.width * s), int(img.height * s)
    im = img.resize((w, h), Image.LANCZOS)
    a = im.split()[3].point(lambda v: int(v * min(1, p * 2.2)))
    im.putalpha(a)
    layer.alpha_composite(im, (int(cx - w / 2), int(cy - h / 2)))


def text_img(txt, font, fill=None, gradient=None, pad=40, shadow=True):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    b = d.textbbox((0, 0), txt, font=font)
    w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - b[0], pad - b[1]), txt, font=font, fill=255)
    if gradient:
        face = R.gradient_fill((w, h), gradient).convert("RGBA")
    else:
        face = Image.new("RGBA", (w, h), fill + (255,))
    face.putalpha(mask)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.75)))
        out.alpha_composite(sh, (0, 10))
    out.alpha_composite(face)
    return out


def badge_img(txt, font):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    b = d.textbbox((0, 0), txt, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    px, py = 70, 40
    w, h = tw + 2 * px, th + 2 * py
    out = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, 20 + w, 30 + h), 26, fill=150)
    shadow = Image.new("RGBA", out.size, (0, 0, 0, 0))
    shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(shadow)
    box = R.gradient_fill((w, h), GOLD_STOPS).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255)
    box.putalpha(m)
    out.alpha_composite(box, (20, 20))
    ImageDraw.Draw(out).text((20 + px - b[0], 20 + py - b[1]), txt, font=font, fill=(120, 8, 16))
    return out


def hook_frames(folder):
    l1 = text_img("31 DÉC", R.anton(330), gradient=GOLD_STOPS)
    l2 = text_img("BANA CAPITALE EN LIVE", R.anton(185), fill=(255, 255, 255))
    l3 = badge_img("COUPLE 50 000F", R.anton(150))
    # dégradé sombre en bas, pour la lisibilité
    grad = Image.new("L", (1, H), 0)
    for y in range(H):
        grad.putpixel((0, y), int(215 * max(0, (y - H * 0.42) / (H * 0.58)) ** 1.2))
    grad = grad.resize((W, H))
    n = int(HOOK * FPS)
    for f in range(n):
        t = f / FPS
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g.putalpha(grad.point(lambda v: int(v * ease(t / 0.25))))
        lay.alpha_composite(g)
        slam(lay, l1, W / 2, 1380, (t - 0.00) / 0.28)
        slam(lay, l2, W / 2, 1690, (t - 0.45) / 0.28)
        slam(lay, l3, W / 2, 1960, (t - 0.90) / 0.28)
        lay.save(folder / f"h{f:03d}.png", compress_level=1)


# ------------------------------------------------------------------ montage
def build(src):
    out = HERE / "rendu"
    out.mkdir(exist_ok=True)
    dst = out / "saint-sylvestre-bana-capitale-25s-4k.mp4"
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        hook_frames(t)
        args = ["ffmpeg", "-v", "error", "-y"]
        for a, b, *_ in SEGMENTS:
            args += ["-ss", f"{a}", "-t", f"{b - a:.3f}", "-i", str(src)]
        args += ["-framerate", str(FPS), "-i", str(t / "h%03d.png")]
        hk = len(SEGMENTS)
        fc, vl, al = [], [], []
        for i, (a, b, z0, z1, dy) in enumerate(SEGMENTS):
            d = b - a
            z = f"({z0}+({z1}-{z0})*t/{d:.3f})" if z0 != z1 else f"{z0}"
            fc.append(
                f"[{i}:v]fps={FPS},setpts=PTS-STARTPTS,"
                f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=lanczos,"
                f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2+ih*{dy},setsar=1,format=yuv420p[v{i}]")
            fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,"
                      f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
            vl.append(f"[v{i}]")
            al.append(f"[a{i}]")
        n = len(SEGMENTS)
        fc.append("".join(vl) + f"concat=n={n}:v=1:a=0[vc]")
        fc.append("".join(al) + f"concat=n={n}:v=0:a=1[ac]")
        fc.append(f"[vc]tpad=stop_mode=clone:stop_duration=1,trim=0:{TOTAL}[vt]")
        fc.append(f"[{hk}:v]format=rgba,setpts=PTS-STARTPTS[hk]")
        fc.append("[vt][hk]overlay=0:0:eof_action=pass,unsharp=5:5:0.5,format=yuv420p[vo]")
        fc.append(f"[ac]apad,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 0.8}:d=0.8,"
                  "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
        args += ["-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]",
                 "-c:v", "libx264", "-profile:v", "high", "-level", "5.2", "-preset", "slow",
                 "-b:v", "12M", "-maxrate", "16M", "-bufsize", "24M", "-r", str(FPS),
                 "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                 "-map_metadata", "-1", "-metadata:s:v", "handler_name=VideoHandler",
                 "-metadata:s:a", "handler_name=SoundHandler", "-fflags", "+bitexact", str(dst)]
        subprocess.run(args, check=True)
    return dst


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
