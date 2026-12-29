"""Reel 9:16 (4K) « Saint Sylvestre avec Bana Capitale » : sous-titres animés mot à mot, silences coupés.

Sources (non versionnées, trop lourdes) :
  1. « invitation bc.mov »          : les membres de Bana Capitale invitent (passage en lingala gardé, sans sous-titres)
  2. « entrée st sylvestre.mov »     : tarifs, programme, réservation, affiche (voix off)
Style des sous-titres d'après la vidéo de référence du client : mots qui apparaissent un à un
(fondu + flou), empilés en escalier, tailles mélangées ; mots forts en Anton (or ou blanc),
mots de liaison en Helvetica gras italique. Polices WBR : Anton + Helvetica (TeX Gyre Heros).

Usage : python3 reel.py "<invitation bc.mov>" "<entrée st sylvestre.mov>"
Sortie : rendu/reel-saint-sylvestre-bana-capitale-9x16-4k.mp4
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[1] / "well-brunch-reel" / "fonts"
W, H, FPS = 2160, 3840, 30
SRC_W, SRC_H = 2560, 1440

# ------------------------------------------------------------------ découpe (source, début, fin, zoom)
# Silences et hésitations retirés ; zooms de coupe alternés sur l'invitation.
CLIPS = [
    (0, 0.00, 3.28, 1.00),     # « Pour une soirée 100% live congolais »
    # passage en lingala : gardé sans sous-titres, seules ses pauses sont retirées
    (0, 3.28, 12.08, 1.12),
    (0, 12.88, 16.52, 1.00),
    (0, 16.80, 21.17, 1.12),
    (0, 21.50, 24.52, 1.00),
    (0, 24.76, 26.90, 1.14),
    (0, 27.48, 29.44, 1.00),
    (0, 29.68, 30.28, 1.12),
    (0, 30.55, 33.92, 1.00),   # « Venez nombreux, venez voir le spectacle en famille »
    (0, 33.92, 37.90, 1.12),   # « Rumba ! Ça c'est l'Orchestre International Bana Capitale »
    (0, 37.90, 40.62, 1.00),   # « et le 31 ça va péter, ça va bouger »
    (0, 40.70, 42.52, 1.14),   # « non, faut pas rester à la maison »
    (0, 43.68, 44.36, 1.00),   # « on est là ! »
    (1, 0.00, 5.66, 1.00),     # tarifs
    (1, 5.86, 10.56, 1.00),    # places limitées
    (1, 11.08, 18.46, 1.00),   # programme
    (1, 19.02, 21.64, 1.00),   # réservation : 07 47 79 95 07
    (1, 21.95, 24.24, 1.00),
    (1, 24.68, 30.64, 1.00),   # 05 66 92 33 91
    (1, 30.94, 34.38, 1.00),   # 07 48 94 93 01
    (1, 34.38, 37.30, 1.00),   # affiche finale
]
# cadrage dans le 9:16 : (largeur recadrée dans la source, taille à l'écran, position verticale)
PANEL = {0: (1920, (2160, 1620), 1110), 1: (2560, (2160, 1216), 1312)}
ZONES = {0: (600, 3250), 1: (700, 3170)}      # centre vertical des sous-titres (haut, bas)

# ------------------------------------------------------------------ sous-titres
# styles : B = Anton or, W = Anton blanc, h = Helvetica gras italique blanc, y = idem en or
# groupe = (source, [lignes], zone) ; ligne = [(texte, style, temps du mot dans la source)]
G = [
    (0, [[("Pour", "h", 0.00), ("une", "h", 0.14)], [("SOIRÉE", "W", 0.32)],
         [("100%", "B", 0.68), ("LIVE", "W", 1.50)], [("CONGOLAIS", "B", 2.12)]], "bas"),
    (0, [[("Venez", "h", 30.98)], [("NOMBREUX", "B", 31.40)]], "haut"),
    (0, [[("venez voir", "h", 32.34)], [("LE SPECTACLE", "W", 32.86)], [("en famille", "y", 33.22)]], "bas"),
    (0, [[("RUMBA !", "B", 33.94)]], "haut"),
    (0, [[("ça c'est", "h", 35.10)], [("l'Orchestre", "h", 35.60)], [("INTERNATIONAL", "W", 36.08)]], "bas"),
    (0, [[("BANA", "B", 36.76)], [("CAPITALE", "B", 36.94)]], "haut"),
    (0, [[("et le", "h", 37.94)], [("31", "B", 37.98)], [("ça va", "h", 38.46), ("PÉTER", "W", 38.84)]], "bas"),
    (0, [[("ça va", "h", 39.56)], [("BOUGER", "B", 40.08)]], "haut"),
    (0, [[("non, faut pas", "h", 40.78)], [("RESTER", "W", 41.74)], [("à la", "h", 41.92)],
         [("MAISON", "B", 42.18)]], "bas"),
    (0, [[("ON EST", "W", 43.78)], [("LÀ !", "B", 44.00)]], "haut"),
    # tarifs (entrée, enfant, solo, couple) : pas de sous-titres, à la demande du client
    (1, [[("ATTENTION", "B", 5.90)], [("nombre de places", "h", 7.00)], [("LIMITÉ", "W", 7.66)]], "haut"),
    (1, [[("un événement", "h", 8.46)], [("à ne", "h", 9.26)], [("SURTOUT PAS", "W", 9.56)],
         [("RATER", "B", 10.26)]], "bas"),
    (1, [[("au", "h", 11.14)], [("PROGRAMME", "B", 11.26)]], "haut"),
    (1, [[("DÎNER", "W", 11.92)]], "bas"),
    (1, [[("orchestre", "h", 13.02)], [("RUMBA", "B", 13.44)], [("live", "y", 13.84)]], "haut"),
    (1, [[("KARAOKÉ", "W", 14.58)]], "bas"),
    (1, [[("TOMBOLA", "B", 15.52)]], "haut"),
    (1, [[("feu", "h", 16.38)], [("D'ARTIFICE", "W", 16.48)]], "bas"),
    (1, [[("ambiance", "h", 17.56)], [("DJ", "B", 17.96)]], "haut"),
    (1, [[("réservation au", "h", 19.08)],
         [("07", "W", 20.24), ("47", "W", 20.76), ("79", "W", 21.34), ("95", "W", 22.54), ("07", "W", 23.30)]],
     "bas"),
    (1, [[("ou au", "h", 24.70)],
         [("05", "B", 24.94), ("66", "B", 25.50), ("92", "B", 26.28), ("33", "B", 27.20), ("91", "B", 28.00)]],
     "bas"),
    (1, [[("ou encore au", "h", 29.50)],
         [("07", "W", 30.12), ("48", "W", 30.96), ("94", "W", 31.34), ("93", "W", 32.44), ("01", "W", 33.48)]],
     "bas"),
]

BIG, SMALL = 250, 128                     # tailles visibles (px) : mots forts / mots de liaison
GOLD, WHITE = "&H0042C2F2&", "&H00FFFFFF&"   # BGR : or #F2C242
# correspondance taille visible (Pillow) -> taille ASS, et position de la ligne de base (mesurées)
K = {"A": 0.57, "H": 0.826}
BASE = {"A": 0.81, "H": 0.765}
PIL_FONT = {"A": str(FONTS / "Anton-Regular.ttf"), "H": str(FONTS / "texgyreheros-bold.otf")}
OFFSETS = [-70, 80, -40, 100, -90]       # escalier horizontal, ligne par ligne


def out_time(src, t):
    """Temps dans le montage d'un instant t de la source (None s'il a été coupé)."""
    acc = 0.0
    for s, a, b, _ in CLIPS:
        if s == src and a - 0.02 <= t < b:
            return acc + max(0.0, t - a)
        acc += b - a
    return None


def ass_time(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_file(path, total):
    fonts = {k: {sz: ImageFont.truetype(f, sz) for sz in (BIG, SMALL)} for k, f in PIL_FONT.items()}
    events = []
    starts = []
    for src, lines, zone in G:
        starts.append(out_time(src, lines[0][0][2]))
    for gi, (src, lines, zone) in enumerate(G):
        g0 = starts[gi]
        g1 = starts[gi + 1] if gi + 1 < len(starts) else g0 + 3.0
        last = out_time(src, lines[-1][-1][2])
        g1 = min(g1, max(last + 1.6, g0 + 1.2))
        # mise en page
        rows = []
        for li, line in enumerate(lines):
            parts = []
            for txt, st, t in line:
                fam = "A" if st in "BW" else "H"
                size = BIG if fam == "A" else SMALL
                f = fonts[fam][size]
                w = f.getlength(txt)
                parts.append((txt, st, t, fam, size, w))
            gap = 34
            lw = sum(p[5] for p in parts) + gap * (len(parts) - 1)
            cap = max(BIG * 0.86 if p[3] == "A" else SMALL * 0.74 for p in parts)
            rows.append((parts, lw, cap, OFFSETS[li % len(OFFSETS)] if len(lines) > 1 else 0))
        lead = 26
        block_h = sum(r[2] for r in rows) + lead * (len(rows) - 1)
        cy = ZONES[src][0 if zone == "haut" else 1]
        y = cy - block_h / 2
        for parts, lw, cap, off in rows:
            y += cap
            x = W / 2 + off - lw / 2
            x = max(90, min(W - 90 - lw, x))
            for txt, st, t, fam, size, w in parts:
                ts = out_time(src, t)
                if ts is None:
                    continue
                fs = size / K[fam]
                py = y - BASE[fam] * fs
                col = GOLD if st in "By" else WHITE
                ital = r"\i1" if fam == "H" else ""
                tag = (rf"{{\an7\pos({x:.0f},{py:.0f})\fn{'Anton' if fam == 'A' else 'TeX Gyre Heros'}"
                       rf"\b{0 if fam == 'A' else 1}{ital}\fs{fs:.0f}\c{col}\bord5\3c&H000000&\3a&H50&\shad9\4a&H50&"
                       rf"\fad(70,110)\blur10\t(0,150,\blur0)}}")
                events.append(f"Dialogue: 0,{ass_time(ts)},{ass_time(g1)},S,,0,0,0,,{tag}{txt}")
                x += w + 34
            y += lead
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Anton,200,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,8,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # barre de progression dorée en bas (pousse à regarder jusqu'au bout)
    bar = []
    steps = int(total * 10)
    for i in range(steps):
        t0, t1 = i / 10, (i + 1) / 10
        wbar = W * t1 / total
        bar.append(f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},S,,0,0,0,,"
                   rf"{{\an7\pos(0,0)\bord0\shad0\c&H0042C2F2&\p1}}m 0 3790 l {wbar:.0f} 3790 {wbar:.0f} 3804 0 3804{{\p0}}")
    path.write_text(head + "\n".join(events + bar) + "\n", encoding="utf-8")


def build(src_files):
    """Deux passes pour tenir en mémoire : chaque plan est préparé seul (9:16, 4K, quasi sans perte),
    puis les plans sont assemblés et les sous-titres, le flash et le son final sont ajoutés."""
    out = HERE / "rendu"
    out.mkdir(exist_ok=True)
    dst = out / "reel-saint-sylvestre-bana-capitale-9x16-4k.mp4"
    total = sum(b - a for _, a, b, _ in CLIPS)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        ass = t / "subs.ass"
        ass_file(ass, total)
        (HERE / "sous-titres.ass").write_text(ass.read_text(encoding="utf-8"), encoding="utf-8")
        acc, flash, parts = 0.0, None, []
        for i, (s, a, b, z) in enumerate(CLIPS):
            d = b - a
            cw, (pw, ph), py = PANEL[s]
            zw, zh = int(pw * z) // 2 * 2, int(ph * z) // 2 * 2
            fc = (f"[0:v]fps={FPS},setpts=PTS-STARTPTS,scale={SRC_W}:{SRC_H},split[s][f];"
                  f"[s]scale=540:960:force_original_aspect_ratio=increase,crop=540:960,boxblur=26:3,"
                  f"eq=brightness={-0.24 if s == 0 else -0.42}:saturation=1.1,scale={W}:{H},setsar=1[b];"
                  f"[f]crop={cw}:{SRC_H}:({SRC_W}-{cw})/2:0,scale={zw}:{zh}:flags=lanczos,"
                  f"crop={pw}:{ph}:(iw-{pw})/2:(ih-{ph})/2,setsar=1[p];"
                  f"[b][p]overlay=(W-w)/2:{py},format=yuv420p[v];"
                  f"[0:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.03,"
                  f"afade=t=out:st={d - 0.04:.3f}:d=0.04[a]")
            part = t / f"p{i:02d}.mkv"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-ss", f"{a}", "-t", f"{d:.3f}",
                            "-i", str(src_files[s]), "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-c:a", "pcm_s16le",
                            str(part)], check=True)
            parts.append(part)
            if i > 0 and CLIPS[i - 1][0] != s:
                flash = acc
            acc += d
        lst = t / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        fc = (f"color=white:s={W}x{H}:r={FPS}:d={total:.3f},format=rgba,colorchannelmixer=aa=0.85[wf];"
              f"[0:v][wf]overlay=0:0:enable='between(t,{flash:.3f},{flash + 0.1:.3f})'[vf];"
              f"[vf]ass={ass}:fontsdir={FONTS},unsharp=5:5:0.4,format=yuv420p[vo];"
              f"[0:a]afade=t=out:st={total - 0.6:.3f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]",
                        "-c:v", "libx264", "-profile:v", "high", "-level", "5.2", "-preset", "slow",
                        "-b:v", "12M", "-maxrate", "16M", "-bufsize", "24M", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                        "-map_metadata", "-1", "-metadata:s:v", "handler_name=VideoHandler",
                        "-metadata:s:a", "handler_name=SoundHandler", "-fflags", "+bitexact", str(dst)],
                       check=True)
    return dst, total


if __name__ == "__main__":
    print(build([Path(sys.argv[1]), Path(sys.argv[2])]))
