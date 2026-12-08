"""Sound design du générique avec prix : chaque whoosh est calé sur son PIC (pas sur son début),
spatialisé gauche/droite selon le sens du mouvement, et compressé par la voix (side-chain) pour
qu'il ne la couvre jamais.  Usage : python3 mix_sfx.py  (depuis le dossier generique-fin)"""
import subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SRC = "generique-fin-gei-avec-prix-1080x1920.mp4"   # on reprend l'image, on refait le son
OUT = "generique-fin-gei-avec-prix-sfx-1080x1920.mp4"
DUR = 20.3

# pic mesuré de chaque son (s) et partie utile à garder
SND = {
    "dragon":  ("sons/whoosh-dragon.mp3", 0.16, 0.57),
    "flutter": ("sons/whoosh-flutter.mp3", 0.36, 0.89),
    "flight":  ("sons/whoosh-take-flight.mp3", 0.69, 1.6),
    "end":     ("sons/whoosh-end.mp3", 0.57, 1.2),
    "real":    ("sons/whoosh-short-realistic.mp3", 0.82, 2.12),
}
# (son, instant visuel visé pour le pic, gain, pan -1 gauche … +1 droite, inversé ?, commentaire)
CUES = [
    ("dragon",  0.25, 1.00,  0.0, False, "pop du logo"),
    ("flutter", 0.55, 0.64,  0.2, False, "étiquette PRIX D'ACQUISITION"),
    ("flight",  1.00, 0.96, -0.6, False, "carte 75 M arrive par la gauche"),
    ("flutter", 2.75, 0.45,  0.0, False, "« — OU — »"),
    ("real",    3.20, 1.00,  0.6, False, "carte 95 M arrive par la droite"),
    ("end",     4.80, 0.88,  0.0, True,  "aspiration inversée vers la transition"),
    ("dragon",  8.30, 1.00, -0.6, False, "chevrons ‹‹ depuis la gauche"),
    ("flutter", 9.60, 0.48,  0.0, False, "trait jaune qui se dessine"),
    ("end",    10.90, 0.80,  0.0, False, "la villa monte"),
    ("flight", 12.50, 0.96,  0.0, False, "bandeau vert"),
    ("dragon", 12.95, 1.00,  0.0, False, "pop de la carte WhatsApp"),
    ("end",    19.85, 0.72,  0.0, False, "sortie / fondu final"),
]

inputs = ["-i", SRC, "-i", "sons/voix-off-fin-avec-prix.mp3"]
chains, labels = [], []
for k, (name, t, gain, pan, rev, _) in enumerate(CUES):
    path, peak, keep = SND[name]
    inputs += ["-i", path]
    idx = k + 2
    if rev:   # inversé : le pic tombe à (keep - peak) dans le son retourné ; on aligne la FIN audible sur t
        start = max(0.0, t - (keep - 0.2))
        f = f"atrim=0:{keep},areverse"
    else:
        start = max(0.0, t - peak)
        f = f"atrim=0:{keep}"
    gl, gr = (1 - max(pan, 0)) * gain, (1 + min(pan, 0)) * gain
    ms = int(start * 1000)
    chains.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono,{f},afade=t=out:st={keep*0.7:.2f}:d={keep*0.3:.2f},"
                  f"pan=stereo|c0={gl:.3f}*c0|c1={gr:.3f}*c0,adelay={ms}|{ms}[s{k}]")
    labels.append(f"[s{k}]")

BOOMS = [1.00, 3.20, 12.95]   # temps forts : 75 M, 95 M, carte WhatsApp
for j, t in enumerate(BOOMS):
    ms = int((t - 0.02) * 1000)
    chains.append(f"aevalsrc='0.9*sin(2*PI*(38+30*exp(-6*t))*t)*exp(-5*t)':s=48000:d=0.7,aformat=channel_layouts=stereo,adelay={ms}|{ms}[b{j}]")
    labels.append(f"[b{j}]")
fc = ";".join(chains)
fc += f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{DUR}[sfx]"
fc += ";[1:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,aformat=channel_layouts=stereo,apad,atrim=0:" + str(DUR) + ",asplit=2[vo][key]"
# side-chain : les effets baissent d'environ 6 dB quand la voix parle, puis remontent aussitôt
fc += ";[sfx][key]sidechaincompress=threshold=0.05:ratio=2.2:attack=10:release=200[sfxd]"
fc += f";[vo][sfxd]amix=inputs=2:normalize=0,alimiter=limit=0.8:level=0,afade=t=out:st={DUR-0.5}:d=0.5[a]"

cmd = ["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", fc,
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
       "-t", str(DUR), "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
for c in CUES: print(f"{c[1]:6.2f}s  {c[0]:8s} {c[5]}")
print(OUT)
