#!/usr/bin/env python3
"""Retouche photo @maenarbny : version « naturel pro » et version « artistique ».

Aucune retouche du visage ou de la peau (pas de lissage, pas de déformation) :
lumière, couleur, cadrage, halo des LED, vignette, grain.

Usage : python3 reel/retouche.py photos.json dossier_sortie
photos.json : [{"src": "...jpg", "name": "groupe", "crop": [x, y, w, h] (facultatif)}]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np


def to_f(img):
    return img.astype(np.float32) / 255.0


def to_u8(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def crop_45(img, box=None):
    """Recadrage 4:5 (format portrait Instagram)."""
    h, w = img.shape[:2]
    if box:
        x, y, cw, ch = box
        return img[y:y + ch, x:x + cw]
    th = int(w * 5 / 4)
    if th <= h:
        y = (h - th) // 2
        return img[y:y + th]
    tw = int(h * 4 / 5)
    x = (w - tw) // 2
    return img[:, x:x + tw]


def white_balance(img, target_a=1.0, target_b=5.0, strength=0.6):
    """Neutralise une dominante (couleur moyenne des tons moyens), en gardant une légère chaleur."""
    lab = cv2.cvtColor(to_u8(img), cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[:, :, 0]
    mid = (L > 50) & (L < 205)
    da = (lab[:, :, 1][mid].mean() - 128 - target_a) * strength
    db = (lab[:, :, 2][mid].mean() - 128 - target_b) * strength
    lab[:, :, 1] -= da
    lab[:, :, 2] -= db
    return to_f(cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))


def tone(img, target_mid=0.45, shadows=0.12, highlights=0.18):
    """Exposition + rattrapage des ombres et des hautes lumières (sur la luminance)."""
    lum = img @ np.array([0.114, 0.587, 0.299], np.float32)
    med = float(np.median(lum))
    gain = np.clip(target_mid / max(med, 1e-3), 0.85, 1.25)
    out = img * gain
    lum = np.clip(lum * gain, 1e-4, None)
    # ombres relevées, hautes lumières adoucies (courbe douce appliquée au ratio de luminance)
    new = lum + shadows * (1 - lum) ** 3 * lum ** 0.5 - highlights * np.clip(lum - 0.7, 0, None) ** 2 * 3
    out = out * (new / lum)[:, :, None]
    return np.clip(out, 0, 1)


def clarity(img, amount=0.35):
    """Netteté des détails moyens (CLAHE sur la luminance, mélangé doucement)."""
    lab = cv2.cvtColor(to_u8(img), cv2.COLOR_BGR2LAB)
    L = lab[:, :, 0]
    cl = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(L)
    lab[:, :, 0] = cv2.addWeighted(L, 1 - amount, cl, amount, 0)
    return to_f(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR))


def vibrance(img, amount=0.18, green_boost=0.12):
    """Couleurs plus vivantes sans toucher la peau (les teintes orangées sont protégées)."""
    hsv = cv2.cvtColor(to_u8(img), cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s = hsv[:, :, 0], hsv[:, :, 1] / 255.0
    skin = np.exp(-((h - 12) / 9) ** 2)                  # teintes peau (~0-25 sur 180)
    green = np.exp(-((h - 72) / 14) ** 2)                 # verts de l'uniforme
    boost = amount * (1 - s) * (1 - 0.85 * skin) + green_boost * green
    hsv[:, :, 1] = np.clip(s * (1 + boost), 0, 1) * 255
    return to_f(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR))


def film_grade(img):
    """Étalonnage film : noirs mats, ombres vert profond, hautes lumières crème."""
    lum = (img @ np.array([0.114, 0.587, 0.299], np.float32))[:, :, None]
    sh = np.clip(1 - lum * 2.2, 0, 1)
    hi = np.clip((lum - 0.55) * 2.2, 0, 1)
    out = img + sh * np.array([0.012, 0.020, -0.006], np.float32)      # BGR : ombres vert/bleu-vert
    out = out + hi * np.array([-0.025, 0.004, 0.022], np.float32)       # hautes lumières crème chaude
    out = 0.012 + out * 0.985                                           # noirs à peine mats (pas de voile)
    x = np.clip(out, 0, 1)
    out = x + 0.22 * (x - 0.5) * (1 - np.abs(2 * x - 1))               # contraste en S (image dense)
    return np.clip(out, 0, 1)


def led_bloom(img, thresh=0.88, strength=0.85):
    """Halo lumineux autour des LED (zones très claires et peu saturées)."""
    u8 = to_u8(img)
    hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)
    v = hsv[:, :, 2] / 255.0
    s = hsv[:, :, 1] / 255.0
    mask = np.clip((v - thresh) / (1 - thresh), 0, 1) * (s < 0.25)
    src = img * mask[:, :, None]
    h = img.shape[0]
    glow = sum(cv2.GaussianBlur(src, (0, 0), h * r) for r in (0.004, 0.012, 0.03)) / 3
    glow = glow * np.array([1.05, 1.0, 0.92], np.float32)              # léger reflet froid des LED
    return 1 - (1 - img) * (1 - np.clip(glow * strength * 2.2, 0, 1))  # mode « écran »


def vignette(img, amount=0.22):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w * 0.7)) ** 2 + ((yy - h * 0.46) / (h * 0.7)) ** 2)
    return img * (1 - amount * np.clip(d - 0.5, 0, 1) ** 1.6)[:, :, None]


def grain(img, amount=0.018, seed=1):
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    g = rng.normal(0, 1, (h // 2, w // 2, 1)).astype(np.float32)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)[:, :, None]
    lum = img.mean(axis=2, keepdims=True)
    return img + g * amount * (0.4 + 0.6 * (1 - np.abs(2 * lum - 1)))  # surtout dans les tons moyens


def sharpen(img, amount=0.35):
    blur = cv2.GaussianBlur(img, (0, 0), 1.2)
    return np.clip(img + amount * (img - blur), 0, 1)


def naturel(img):
    x = white_balance(img, target_b=9, strength=0.4)       # on garde la chaleur de la lumière
    x = tone(x, shadows=0.07, highlights=0.2)
    x = clarity(x, 0.3)
    x = vibrance(x, 0.15, 0.08)
    return sharpen(x, 0.3)


def artistique(img):
    x = white_balance(img, target_b=7)
    x = tone(x, target_mid=0.40, shadows=0.04, highlights=0.22)
    x = clarity(x, 0.4)
    x = vibrance(x, 0.2, 0.15)
    x = film_grade(x)
    x = led_bloom(x)
    x = vignette(x)
    x = sharpen(x, 0.25)
    return grain(x)


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for p in spec:
        img = to_f(crop_45(cv2.imread(p["src"]), p.get("crop")))
        for label, fn in (("naturel", naturel), ("artistique", artistique)):
            dst = out / f"{p['name']}_{label}.jpg"
            cv2.imwrite(str(dst), to_u8(fn(img)), [cv2.IMWRITE_JPEG_QUALITY, 95])
            print(dst)


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------ retouches locales
def clean_sole(img, box, passes=((15, 0.25),)):
    """Plusieurs passes : petites taches puis plus grosses (taille de noyau, relief gardé)."""
    for k, rel in passes:
        img = _clean_sole_pass(img, box, k, rel)
    return img


def _clean_sole_pass(img, box, k=15, keep_relief=0.25):
    """Nettoie une semelle blanche dans `box` (x, y, w, h) : taches brunes neutralisées,
    petites taches sombres comblées ; les rainures (ombres grises) sont gardées."""
    x, y, w, h = box
    roi = to_u8(img[y:y + h, x:x + w])
    lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A, B = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    # masque de la semelle : grande zone claire et peu colorée
    sole = (cv2.GaussianBlur(L, (0, 0), 6) > 120).astype(np.uint8)
    sole = cv2.morphologyEx(sole, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    n, lbl, stats, _ = cv2.connectedComponentsWithStats(sole)
    if n > 1:
        sole = (lbl == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    sole = cv2.erode(sole, np.ones((9, 9), np.uint8)).astype(np.float32)
    a0, b0 = np.median(A[sole > 0]), np.median(B[sole > 0])
    # saleté : tout ce qui est plus sombre que la semelle autour (fermeture morphologique)
    # ou plus brun ; on remplace par la semelle « propre » en gardant un peu du relief
    closed = cv2.morphologyEx(L, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    closed = cv2.GaussianBlur(closed, (0, 0), 2)
    dark = np.clip((closed - L - 6) / 14, 0, 1)
    brown = np.clip((B - b0 - 2) / 8, 0, 1)
    stain = np.clip(dark + brown, 0, 1) * sole
    stain = cv2.GaussianBlur(stain, (0, 0), 1.2)
    relief = keep_relief * (L - closed)                # garde une partie du relief des rainures
    lab[:, :, 1] = A + (a0 - A) * stain
    lab[:, :, 2] = B + (b0 - B) * stain
    lab[:, :, 0] = L + ((closed + relief) - L) * stain
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    img = img.copy()
    img[y:y + h, x:x + w] = to_f(out)
    return img


def straighten(img, angle_deg):
    """Redresse l'image d'un petit angle, puis recadre pour enlever les bords vides."""
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle_deg, 1.0)
    a = abs(np.radians(angle_deg))
    s = 1 / (np.cos(a) - np.sin(a) * max(h / w, w / h) * 0.5 + 1e-6)   # zoom pour couvrir les coins
    M[:, :2] *= min(s, 1.12)
    M[:, 2] += (np.array([w / 2, h / 2]) - M[:, :2] @ np.array([w / 2, h / 2]))
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def measure_tilt(img):
    """Angle moyen des lignes verticales (planches, montants de porte), en degrés."""
    g = cv2.cvtColor(to_u8(img), cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(g, 60, 160)
    lines = cv2.HoughLinesP(e, 1, np.pi / 720, 120, minLineLength=img.shape[0] // 6, maxLineGap=12)
    angs = []
    for x1, y1, x2, y2 in (lines.reshape(-1, 4) if lines is not None else []):
        a = np.degrees(np.arctan2(x2 - x1, y2 - y1))
        a = (a + 90) % 180 - 90
        if abs(a) < 6:
            angs.append(a)
    return float(np.median(angs)) if angs else 0.0


def person_mask(img):
    """Masque de la personne (mediapipe), pour sculpter la lumière."""
    import editorial
    seg = editorial.Segmenter()
    u8 = to_u8(img)
    m = None
    for _ in range(2):
        m = seg.person(u8)
    return cv2.GaussianBlur(m, (0, 0), img.shape[0] * 0.006)[:, :, None] if m.ndim == 2 else \
        cv2.GaussianBlur(m[:, :, 0], (0, 0), img.shape[0] * 0.006)[:, :, None]


def sculpt_light(img, mask, bg=0.86, subject=1.06):
    """Fond légèrement assombri, personne légèrement éclairée : le sujet ressort, rien n'est déformé."""
    return np.clip(img * (bg + (subject - bg) * mask), 0, 1)


def recolor_leds(img, color_bgr=(0.17, 0.02, 0.82), thresh=0.86, spill=0.35, region=None):
    """LED blanches -> couleur (rouge cerise #D2042D par défaut), avec reflet coloré autour.
    `region` (x, y, w, h) : zone des lunettes, pour ne pas recolorer d'autres reflets."""
    u8 = to_u8(img)
    hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)
    v, s = hsv[:, :, 2] / 255.0, hsv[:, :, 1] / 255.0
    core = np.clip((v - thresh) / (1 - thresh), 0, 1) * (s < 0.3)
    if region is not None:
        x, y, w, h_ = region
        keep = np.zeros_like(core)
        keep[y:y + h_, x:x + w] = 1
        core = core * keep
    core = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 1.0)[:, :, None]
    col = np.array(color_bgr, np.float32)
    tinted = img * (1 - core) + core * (0.15 + 0.85 * col)          # cœur des LED : vraiment rouge
    h = img.shape[0]
    glow = sum(cv2.GaussianBlur(core, (0, 0), h * r)[:, :, None] for r in (0.006, 0.02, 0.05)) / 3
    glow = np.clip(glow * 3.0, 0, 1) * col * spill * 2
    return np.clip(1 - (1 - tinted) * (1 - glow), 0, 1)


def match_exposure(img, target_l):
    """Ajuste la luminosité moyenne (L*, 0-100) par une courbe gamma : les blancs restent blancs."""
    for _ in range(6):
        cur = cv2.cvtColor(to_u8(img), cv2.COLOR_BGR2LAB)[:, :, 0].mean() / 2.55
        if abs(cur - target_l) < 0.7:
            break
        g = np.clip((cur / target_l) ** 1.4, 0.6, 1.6)
        img = np.clip(img, 0, 1) ** g
    return img
