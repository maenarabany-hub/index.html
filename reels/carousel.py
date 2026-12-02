#!/usr/bin/env python3
"""Carrousel Instagram 1080x1350 dans la DA « condensé + accent + bandeaux pseudo », version @maenarbny.

Usage : python3 reels/carousel.py dossier_sortie
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
PH = ROOT / "output" / "photos"
ANTON = str(ROOT / "fonts" / "Anton-Regular.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"

W, H = 1080, 1350
HANDLE = "@maenarbny"
CHERRY = (210, 4, 45)        # #D2042D
CHERRY_T = (236, 40, 78)     # cerise un peu plus lumineuse pour le texte sur fond sombre
BLUSH = (246, 200, 210)      # rose pâle des bandeaux
INK = (24, 18, 20)
WHITE = (255, 255, 255)
DARK = (34, 26, 30)
TOTAL = 7


def F(w, s):
    return ImageFont.truetype(INTER.format(w), s)


def A(s):
    return ImageFont.truetype(ANTON, s)


def load(name):
    return Image.open(PH / name).convert("RGB")


def cover(img, w=W, h=H, focus=(0.5, 0.4)):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((int(iw * s + 1), int(ih * s + 1)), Image.LANCZOS)
    x = int((img.width - w) * focus[0])
    y = int((img.height - h) * focus[1])
    return img.crop((x, y, x + w, y + h))


def blurred_bg(img, dark=0.42):
    bg = cover(img).filter(ImageFilter.GaussianBlur(38))
    return Image.blend(bg, Image.new("RGB", bg.size, (12, 8, 10)), 1 - dark)


def shadowed_text(base, xy, text, font, fill, anchor="la", blur=10, alpha=150):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 6), text, font=font, fill=(0, 0, 0, alpha), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(base).text(xy, text, font=font, fill=fill, anchor=anchor)


def fit(text, size, maxw):
    while A(size).getlength(text) > maxw and size > 40:
        size -= 4
    return A(size)


def title(base, lines, x, y, size, align="la", maxw=W - 120, gap=1.16):
    """lines : [[(texte, couleur), ...], ...] en capitales condensées."""
    for line in lines:
        full = "".join(t for t, _ in line)
        f = fit(full, size, maxw)
        tw = f.getlength(full)
        cx = x if align == "la" else x - tw / 2
        for t, col in line:
            shadowed_text(base, (cx, y), t, f, col)
            cx += f.getlength(t)
        y += int(f.size * gap)
    return y


def star(d, cx, cy, r, fill):
    pts = []
    for k in range(8):
        a = math.pi / 4 * k - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def label(base, text, x, y, color=BLUSH, anchor="la"):
    f = F("Bold", 30)
    t = "  ".join(text.upper())
    d = ImageDraw.Draw(base)
    w = f.getlength(t) + 44
    x0 = x if anchor == "la" else x - w / 2
    star(d, x0 + 12, y + 18, 13, CHERRY_T)
    d.text((x0 + 44, y), t, font=f, fill=color)


def ticker(base, y, h=52):
    d = ImageDraw.Draw(base)
    d.rectangle((0, y, W, y + h), fill=BLUSH)
    x, k = -40, 0
    while x < W:
        f = F("Bold" if k % 2 else "Medium", 27)
        d.text((x, y + h / 2), HANDLE, font=f, fill=CHERRY, anchor="lm")
        x += f.getlength(HANDLE) + 28
        k += 1


def footer(base, n):
    d = ImageDraw.Draw(base)
    y = H - 70
    d.ellipse((60, y - 20, 100, y + 20), fill=BLUSH)
    d.text((80, y), "M", font=A(22), fill=CHERRY, anchor="mm")
    d.text((116, y), "maenarbny", font=F("Medium", 26), fill=(235, 225, 228), anchor="lm")
    x0, x1 = 300, W - 150
    seg = (x1 - x0) / TOTAL
    for i in range(TOTAL):
        d.line((x0 + i * seg + 6, y, x0 + (i + 1) * seg - 6, y), fill=CHERRY if i < n else (110, 100, 104), width=4)
    d.text((W - 60, y), f"{n:02d} / {TOTAL:02d}", font=F("Medium", 24), fill=(220, 210, 214), anchor="rm")


def pill(base, text, x, y, fill=BLUSH, fg=CHERRY, size=30, anchor="l"):
    f = F("Bold", size)
    t = "  ".join(text.upper())
    tw = f.getlength(t)
    w, h = tw + 80, size + 40
    x0 = x if anchor == "l" else x - w / 2
    ImageDraw.Draw(base).rounded_rectangle((x0, y, x0 + w, y + h), h // 2, fill=fill)
    ImageDraw.Draw(base).text((x0 + 40, y + h / 2), t, font=f, fill=fg, anchor="lm")


def polaroid(base, img, cx, cy, w, caption, angle=4, focus=(0.5, 0.35)):
    ph = cover(img, w, int(w * 1.1), focus)
    pad, bottom = 22, 90
    card = Image.new("RGBA", (w + 2 * pad, ph.height + pad + bottom), (250, 247, 244, 255))
    card.paste(ph, (pad, pad))
    ImageDraw.Draw(card).text((card.width / 2, ph.height + pad + bottom / 2), caption,
                              font=F("SemiBold", 32), fill=INK, anchor="mm")
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    m = card.split()[3]
    sh.paste((0, 0, 0, 120), (int(cx - card.width / 2) + 10, int(cy - card.height / 2) + 18), m)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    base.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2)))


# ------------------------------------------------------------------ slides
def s1():
    b = cover(load("1_couverture_coup_de_pied.jpg"), focus=(0.5, 0.3)).convert("RGBA")
    g = Image.new("RGBA", b.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for i in range(520):     # dégradé sombre en bas pour lire le titre
        gd.line((0, H - 520 + i, W, H - 520 + i), fill=(10, 6, 8, int(200 * (i / 520) ** 1.4)))
    b.alpha_composite(g)
    ticker(b, 0)
    ticker(b, H - 52)
    y = title(b, [[("ON M'A DIT DE", WHITE)], [("CHOISIR ", WHITE), ("UN STYLE", CHERRY_T)]], W / 2, 760, 150, align="mm")
    f = F("Medium", 36)
    t1, t2 = "Ce soir-là ? ", "J'ai pris les trois."
    tw = f.getlength(t1) + F("Bold", 36).getlength(t2)
    x0 = (W - tw) / 2
    d = ImageDraw.Draw(b)
    d.rectangle((x0 - 28, y + 20, x0 + tw + 28, y + 96), fill=(20, 14, 16, 255), outline=BLUSH, width=2)
    d.text((x0, y + 58), t1, font=f, fill=WHITE, anchor="lm")
    d.text((x0 + f.getlength(t1), y + 58), t2, font=F("Bold", 36), fill=WHITE, anchor="lm")
    return b


def s2():
    b = Image.new("RGBA", (W, H), (249, 247, 245, 255))
    d = ImageDraw.Draw(b)
    d.text((70, 90), "20:47", font=F("SemiBold", 34), fill=INK)
    d.text((70, 170), "‹ Notes", font=F("Medium", 40), fill=CHERRY)
    d.text((W / 2, 270), "Becoming Her · avant le show", font=F("Regular", 28), fill=(140, 135, 138), anchor="mm")
    y = 450
    d.text((80, y), "Avant d'entrer en scène,", font=F("Medium", 54), fill=INK)
    t = "ma checklist"
    f = F("Bold", 56)
    d.rectangle((76, y + 78, 84 + f.getlength(t), y + 148), fill=BLUSH)
    d.text((80, y + 76), t, font=f, fill=INK)
    items = [("Lunettes LED ", "chargées"), ("Uniforme ", "repassé"), ("Chaussettes ", "remontées"),
             ("Le trac ", "transformé en énergie")]
    y += 230
    for a, bb in items:
        d.ellipse((80, y + 2, 132, y + 54), fill=CHERRY)
        d.line((94, y + 29, 103, y + 39, 119, y + 18), fill=WHITE, width=6)
        d.text((160, y), a, font=F("Regular", 46), fill=INK)
        d.text((160 + F("Regular", 46).getlength(a), y), bb, font=F("Bold", 46), fill=INK)
        y += 100
    for i, x in enumerate((110, 380, 650, 940)):
        d.ellipse((x - 26, H - 130, x + 26, H - 78), outline=CHERRY, width=4)
    return b


def s3():
    b = blurred_bg(load("3_miroir.jpg")).convert("RGBA")
    label(b, "Les coulisses", 70, 230)
    y = title(b, [[("LE MIROIR,", WHITE)], [("C'EST LÀ QUE ", WHITE), ("ÇA COMMENCE", CHERRY_T)]], 70, 290, 132)
    d = ImageDraw.Draw(b)
    d.text((70, y + 30), "Trois minutes seule avec moi-même.", font=F("Medium", 38), fill=WHITE)
    d.text((70, y + 82), "Puis je deviens quelqu'un d'autre.", font=F("Bold", 38), fill=WHITE)
    polaroid(b, load("3_miroir.jpg"), 720, 960, 330, "juste avant", angle=-5, focus=(0.5, 0.25))
    footer(b, 3)
    return b


def s4():
    b = Image.new("RGBA", (W, H), DARK + (255,))
    label(b, "Le look", W / 2, 150, anchor="ma")
    title(b, [[("ÉCOLIÈRE ", WHITE), ("DU FUTUR", CHERRY_T)]], W / 2, 200, 110, align="mm")
    ph = cover(load("2_mur.jpg"), 820, 860, (0.5, 0.3))
    card = Image.new("RGBA", (ph.width + 16, ph.height + 16), (255, 255, 255, 255))
    card.paste(ph, (8, 8))
    m = Image.new("L", card.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width, card.height), 28, fill=255)
    b.paste(card, ((W - card.width) // 2, 375), m)
    d = ImageDraw.Draw(b)
    t1, t2 = "Uniforme vert, LED blanches, ", "zéro case."
    f1, f2 = F("Medium", 36), F("Bold", 36)
    x0 = (W - f1.getlength(t1) - f2.getlength(t2)) / 2
    d.text((x0, 1290), t1, font=f1, fill=WHITE, anchor="ls")
    d.text((x0 + f1.getlength(t1), 1290), t2, font=f2, fill=WHITE, anchor="ls")
    return b


def s5():
    b = Image.new("RGBA", (W, H), (150, 20, 45, 255))
    d = ImageDraw.Draw(b)
    for k in range(-2, 14):          # vagues verticales
        x0 = k * 90
        pts = [(x0 + 22 * math.sin(y / 70), y) for y in range(0, H + 10, 10)]
        d.line(pts, fill=(176, 34, 62), width=44)
    ticker(b, 0)
    ticker(b, H - 52)
    title(b, [[("CE QUE LA DANSE", WHITE)], [("M'A APPRIS", BLUSH)]], 70, 140, 140)
    items = [("Prendre de la ", "place"), ("Le trac, ça se ", "transforme"), ("Une team, ", "c'est tout"),
             ("Pas besoin de ", "choisir")]
    y = 520
    for i, (a, bb) in enumerate(items):
        x = 70 if i % 2 == 0 else 190
        w = 820
        card = Image.new("RGBA", (w, 120), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, w, 120), 22, fill=(252, 250, 248, 255))
        cd.rounded_rectangle((30, 30, 90, 90), 14, fill=CHERRY)
        cd.text((60, 60), str(i + 1), font=F("Bold", 36), fill=WHITE, anchor="mm")
        cd.text((120, 60), a, font=F("Regular", 44), fill=INK, anchor="lm")
        cd.text((120 + F("Regular", 44).getlength(a), 60), bb, font=F("Bold", 44), fill=INK, anchor="lm")
        card = card.rotate(-1.2 if i % 2 else 1.0, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", b.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 90), (x + 6, y + 12), card.split()[3])
        b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        b.alpha_composite(card, (x, y))
        y += 165
    return b


def s6():
    b = blurred_bg(load("4_groupe.jpg"), dark=0.38).convert("RGBA")
    label(b, "La team", W / 2, 200, anchor="ma")
    y = title(b, [[("SEULE ON VA VITE,", WHITE)], [("ENSEMBLE ON ", WHITE), ("BRILLE", CHERRY_T)]], W / 2, 250, 110,
              align="mm")
    polaroid(b, load("4_groupe.jpg"), W / 2, 880, 500, "ma team", angle=3, focus=(0.5, 0.3))
    footer(b, 6)
    return b


def s7():
    b = blurred_bg(load("1_couverture_coup_de_pied.jpg"), dark=0.34).convert("RGBA")
    label(b, "Au fond, la vraie question", 70, 260)
    y = title(b, [[("ET TOI, TU AS DÉJÀ ÉTÉ", WHITE)], [("UNE AUTRE VERSION ", CHERRY_T), ("?", WHITE)]],
              70, 320, 104)
    d = ImageDraw.Draw(b)
    d.text((70, y + 30), "Raconte-moi en commentaire.", font=F("Medium", 38), fill=WHITE)
    pill(b, "Commente", 70, y + 110)
    polaroid(b, load("2_mur.jpg"), 790, 960, 300, "becoming her", angle=-4, focus=(0.5, 0.25))
    footer(b, 7)
    return b


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "output" / "carrousel")
    out.mkdir(parents=True, exist_ok=True)
    for i, fn in enumerate((s1, s2, s3, s4, s5, s6, s7), 1):
        p = out / f"slide_{i:02d}.jpg"
        fn().convert("RGB").save(p, quality=95)
        print(p)


if __name__ == "__main__":
    main()
