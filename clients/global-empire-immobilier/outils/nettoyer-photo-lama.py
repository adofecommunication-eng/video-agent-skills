"""Retire personnes, motos, bétonnière et gravats de la photo des duplex (LaMa ONNX, retouche par zones)."""
import sys, numpy as np, cv2, onnxruntime as ort

src, model, out, maskout = sys.argv[1:5]
img = cv2.imread(src)  # BGR 2000x1500
H, W = img.shape[:2]
mask = np.zeros((H, W), np.uint8)

# Zones à retirer (x1, y1, x2, y2) en pixels de l'image d'origine 2000x1500
rects = [
    (0, 860, 300, 1440),      # femme en bleu + moto noire à gauche
    (240, 930, 595, 1195),    # moto bleue et blanche
    (520, 910, 705, 1085),    # casiers jaunes, chaise, objets devant la porte
    (645, 860, 805, 1230),    # femme en orange
    (900, 855, 1015, 1175),   # femme en pagne fleuri
    (1435, 810, 1580, 1140),  # homme qui marche
    (1525, 885, 1625, 970),   # chaises bleues
    (1635, 820, 1895, 1210),  # bétonnière + serviette
    (1865, 920, 1985, 1040),  # chaise orange
    (1250, 1105, 1355, 1210), # sacs de ciment
    (1350, 1155, 1470, 1230), # pile de carreaux
    (320, 1180, 985, 1305),   # planches au sol
    (575, 1145, 665, 1185),   # assiette
    (785, 1135, 870, 1180),   # sac plastique
    (835, 1015, 960, 1060),   # chaussures devant la porte
    (1225, 1020, 1295, 1055), # chaussures
    (1580, 1280, 1690, 1325), # marteau
    (1870, 1300, 2000, 1395), # gravats à droite
    (1880, 1400, 1960, 1430), # déchet
    (1535, 1010, 1625, 1045), # sandales
    (5, 1140, 70, 1200),      # bûche à gauche
]
for x1, y1, x2, y2 in rects:
    mask[y1:y2, x1:x2] = 255
mask = cv2.dilate(mask, np.ones((15, 15), np.uint8))
cv2.imwrite(maskout, mask)

sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
names = [i.name for i in sess.get_inputs()]

def lama(crop, m):
    h, w = crop.shape[:2]
    i = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    mm = (cv2.resize(m, (512, 512), interpolation=cv2.INTER_NEAREST) > 127).astype(np.float32)
    feed = {names[0]: i.transpose(2, 0, 1)[None], names[1]: mm[None, None]}
    r = sess.run(None, feed)[0][0].transpose(1, 2, 0)
    if r.max() <= 1.5: r = r * 255
    r = cv2.cvtColor(np.clip(r, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)

res = img.copy()
# Traitement par composantes connexes du masque, avec une marge de contexte
n, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
for k in range(1, n):
    x, y, w, h, _ = stats[k]
    pad = int(max(w, h) * 0.6) + 60
    side = max(w, h) + 2 * pad
    cx, cy = x + w // 2, y + h // 2
    x1, y1 = max(0, cx - side // 2), max(0, cy - side // 2)
    x2, y2 = min(W, x1 + side), min(H, y1 + side)
    x1, y1 = max(0, x2 - side), max(0, y2 - side)
    crop = res[y1:y2, x1:x2]
    m = ((lab[y1:y2, x1:x2] == k) * 255).astype(np.uint8)
    filled = lama(crop, m)
    soft = cv2.GaussianBlur(m, (21, 21), 0).astype(np.float32)[..., None] / 255
    res[y1:y2, x1:x2] = (filled * soft + crop * (1 - soft)).astype(np.uint8)
cv2.imwrite(out, res, [cv2.IMWRITE_JPEG_QUALITY, 94])
print("ok", n - 1, "zones")
