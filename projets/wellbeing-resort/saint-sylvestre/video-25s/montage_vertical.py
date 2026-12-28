"""Version verticale 9:16 (2160x3840) de la recoupe de 25 s : même découpe et même son que montage.py.

Chaque plan 16:9 est posé sur un fond flou de lui-même (les textes incrustés de la vidéo
d'origine restent entiers) :
  - membres de Bana Capitale : recadrés en 4:3 pour être plus grands ;
  - affiche finale : recadrée au carré (l'affiche remplit la largeur) ;
  - autres plans : 16:9 entier.
Accroche (0 – 3 s) : 31 DÉC / BANA CAPITALE EN LIVE / COUPLE 50 000F sous l'image, gardés pendant
toute l'invitation ; logo WBR en haut (sauf sur l'affiche finale).

Usage : python3 montage_vertical.py "<chemin de la vidéo source .mov>"
Sortie : rendu/saint-sylvestre-bana-capitale-25s-9x16-4k.mp4
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

import montage as M

W, H, FPS = 2160, 3840, M.FPS
SRC_W, SRC_H = 2560, 1440
# type de cadrage par plan (même ordre que M.SEGMENTS)
KINDS = ["membres", "membres", "membres", "plein", "plein", "plein", "plein", "plein", "carre"]
PANEL = {  # (recadrage source w, h) -> taille à l'écran, position verticale
    "membres": ((1920, 1440), (2160, 1620), 860),
    "plein": ((2560, 1440), (2160, 1216), 1312),
    "carre": ((1440, 1440), (2160, 2160), 840),
}
AFFICHE_START = sum(b - a for a, b, *_ in M.SEGMENTS[:-1])
MEMBRES_END = sum(b - a for (a, b, *_), k in zip(M.SEGMENTS, KINDS) if k == "membres")


def hook_frames(folder):
    l1 = M.text_img("31 DÉC", M.R.anton(360), gradient=M.GOLD_STOPS)
    l2 = M.text_img("BANA CAPITALE EN LIVE", M.R.anton(200), fill=(255, 255, 255))
    l3 = M.badge_img("COUPLE 50 000F", M.R.anton(165))
    for f in range(int(M.HOOK * FPS)):
        t = f / FPS
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        M.slam(lay, l1, W / 2, 2800, (t - 0.00) / 0.28)
        M.slam(lay, l2, W / 2, 3120, (t - 0.45) / 0.28)
        M.slam(lay, l3, W / 2, 3420, (t - 0.90) / 0.28)
        lay.save(folder / f"h{f:03d}.png", compress_level=1)
    lay.save(folder / "hold.png")              # textes figés pendant toute l'invitation


def logo(folder):
    lg = M.R.LOGO
    h = 300
    lg = lg.resize((int(lg.width * h / lg.height), h), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.alpha_composite(lg, ((W - lg.width) // 2, 330))
    lay.save(folder / "logo.png")


def build(src):
    out = M.HERE / "rendu"
    out.mkdir(exist_ok=True)
    dst = out / "saint-sylvestre-bana-capitale-25s-9x16-4k.mp4"
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        hook_frames(t)
        logo(t)
        args = ["ffmpeg", "-v", "error", "-y"]
        for a, b, *_ in M.SEGMENTS:
            args += ["-ss", f"{a}", "-t", f"{b - a:.3f}", "-i", str(src)]
        n = len(M.SEGMENTS)
        args += ["-framerate", str(FPS), "-i", str(t / "h%03d.png"), "-i", str(t / "logo.png"),
                 "-i", str(t / "hold.png")]
        fc, vl, al = [], [], []
        for i, ((a, b, z0, z1, dy), kind) in enumerate(zip(M.SEGMENTS, KINDS)):
            d = b - a
            (cw, ch), (pw, ph), py = PANEL[kind]
            z = f"({z0}+({z1}-{z0})*t/{d:.3f})" if z0 != z1 else f"{z0}"
            fc.append(f"[{i}:v]fps={FPS},setpts=PTS-STARTPTS,scale={SRC_W}:{SRC_H},split[s{i}][f{i}]")
            fc.append(f"[s{i}]scale=540:960:force_original_aspect_ratio=increase,crop=540:960,"
                      f"boxblur=26:3,eq=brightness=-0.22:saturation=1.1,scale={W}:{H},setsar=1[b{i}]")
            fc.append(f"[f{i}]crop={cw}:{ch}:({SRC_W}-{cw})/2:0,"
                      f"scale=w='trunc({pw}*{z}/2)*2':h='trunc({ph}*{z}/2)*2':eval=frame:flags=lanczos,"
                      f"crop={pw}:{ph}:(iw-{pw})/2:(ih-{ph})/2+ih*{dy},setsar=1[p{i}]")
            fc.append(f"[b{i}][p{i}]overlay=(W-w)/2:{py},format=yuv420p[v{i}]")
            fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,"
                      f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
            vl.append(f"[v{i}]")
            al.append(f"[a{i}]")
        fc.append("".join(vl) + f"concat=n={n}:v=1:a=0[vc]")
        fc.append("".join(al) + f"concat=n={n}:v=0:a=1[ac]")
        fc.append(f"[vc]tpad=stop_mode=clone:stop_duration=1,trim=0:{M.TOTAL}[vt]")
        fc.append(f"[{n}:v]format=rgba,setpts=PTS-STARTPTS[hk]")
        fc.append(f"[vt][{n + 1}:v]overlay=0:0:enable='lt(t,{AFFICHE_START:.3f})'[vl]")
        fc.append(f"[vl][{n + 2}:v]overlay=0:0:enable='between(t,{M.HOOK},{MEMBRES_END:.3f})'[vh]")
        fc.append("[vh][hk]overlay=0:0:eof_action=pass,unsharp=5:5:0.5,format=yuv420p[vo]")
        fc.append(f"[ac]apad,atrim=0:{M.TOTAL},afade=t=out:st={M.TOTAL - 0.8}:d=0.8,"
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
