#!/usr/bin/env python3
"""Carrousel enregistrable « 3 règles pour avoir 4 passions sans burn-out » (DA de carousel.py)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import carousel as C
from carousel import (A, BLUSH, CHERRY, CHERRY_T, DARK, F, H, INK, W, WHITE, blurred_bg, cover, footer, label,
                      pill, polaroid, star, ticker, title)

C.TOTAL = 8
FR = C.ROOT / "output" / "photos" / "frames"


def fr(name):
    return Image.open(FR / name).convert("RGB")


def card(b, x0, y0, x1, y1, r=28, fill=(252, 250, 248, 255)):
    sh = Image.new("RGBA", b.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 14, x1 + 6, y1 + 14), r, fill=(0, 0, 0, 110))
    b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(b).rounded_rectangle((x0, y0, x1, y1), r, fill=fill)


def mixed(d, x, y, parts, size=38, color=WHITE, anchor="la"):
    """parts : [(texte, gras?)] sur une ligne ; anchor « ma » pour centrer."""
    fonts = [F("Bold" if g else "Medium", size) for _, g in parts]
    w = sum(f.getlength(t) for (t, _), f in zip(parts, fonts))
    cx = x - w / 2 if anchor == "ma" else x
    for (t, _), f in zip(parts, fonts):
        d.text((cx, y), t, font=f, fill=color)
        cx += f.getlength(t)


def s1():
    b = cover(fr("face.jpg"), focus=(0.5, 0.2)).convert("RGBA")
    g = Image.new("RGBA", b.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for i in range(640):
        gd.line((0, H - 640 + i, W, H - 640 + i), fill=(10, 6, 8, int(215 * (i / 640) ** 1.3)))
    b.alpha_composite(g)
    ticker(b, 0)
    ticker(b, H - 52)
    d = ImageDraw.Draw(b)
    star(d, 120, 780, 22, BLUSH)
    star(d, W - 120, 780, 22, BLUSH)
    y = title(b, [[("4 PASSIONS,", WHITE)], [("0 ", CHERRY_T), ("BURN-OUT", CHERRY_T)]], W / 2, 740, 165, align="mm")
    f1, f2 = F("Medium", 36), F("Bold", 36)
    t1, t2 = "Mes 3 règles ", "(à enregistrer)"
    tw = f1.getlength(t1) + f2.getlength(t2)
    x0 = (W - tw) / 2
    d.rectangle((x0 - 28, y + 30, x0 + tw + 28, y + 106), fill=(20, 14, 16, 255), outline=BLUSH, width=2)
    d.text((x0, y + 68), t1, font=f1, fill=WHITE, anchor="lm")
    d.text((x0 + f1.getlength(t1), y + 68), t2, font=f2, fill=WHITE, anchor="lm")
    return b


def s2():
    b = Image.new("RGBA", (W, H), (249, 247, 245, 255))
    d = ImageDraw.Draw(b)
    d.text((70, 90), "21:16", font=F("SemiBold", 34), fill=INK)
    d.text((70, 170), "‹ Notes", font=F("Medium", 40), fill=CHERRY)
    d.text((W / 2, 270), "Ce qu'on me dit souvent", font=F("Regular", 28), fill=(140, 135, 138), anchor="mm")
    y = 420
    d.text((80, y), "Quand tu as plusieurs passions,", font=F("Medium", 50), fill=INK)
    t = "tout le monde a un avis"
    f = F("Bold", 52)
    d.rectangle((76, y + 74, 84 + f.getlength(t), y + 142), fill=BLUSH)
    d.text((80, y + 72), t, font=f, fill=INK)
    items = [[("« Choisis ", False), ("UN truc", True), (" »", False)],
             [("« Tu vas ", False), ("t'éparpiller", True), (" »", False)],
             [("« Tu n'iras ", False), ("nulle part", True), (" »", False)],
             [("« Tu vas ", False), ("t'épuiser", True), (" »", False)]]
    y += 230
    for it in items:
        d.ellipse((80, y + 2, 132, y + 54), fill=CHERRY)
        d.line((95, y + 15, 117, y + 41), fill=WHITE, width=6)
        d.line((117, y + 15, 95, y + 41), fill=WHITE, width=6)
        mixed(d, 160, y, it, 44, INK)
        y += 100
    d.text((80, y + 40), "Spoiler : il y a une méthode.", font=F("SemiBold", 40), fill=CHERRY)
    return b


def s3():
    b = blurred_bg(fr("face2.jpg"), dark=0.4).convert("RGBA")
    label(b, "Ma méthode", 70, 470)
    y = title(b, [[("3 RÈGLES POUR", WHITE)], [("TOUT FAIRE", CHERRY_T)]], 70, 530, 160)
    mixed(ImageDraw.Draw(b), 70, y + 30, [("Sans m'épuiser. ", False), ("Sans choisir.", True)], 42)
    footer(b, 3)
    return b


def rule_head(b, n, lines):
    d = ImageDraw.Draw(b)
    t = "R  È  G  L  E    " + str(n)
    d.text((W / 2, 110), t, font=F("Bold", 32), fill=BLUSH, anchor="ma")
    return title(b, lines, W / 2, 170, 120, align="mm")


def s4():
    b = Image.new("RGBA", (W, H), DARK + (255,))
    rule_head(b, 1, [[("UN JOUR,", WHITE)], [("UNE PASSION", CHERRY_T)]])
    card(b, 70, 470, W - 70, 1090)
    d = ImageDraw.Draw(b)
    d.text((110, 505), "Ma semaine", font=F("Bold", 40), fill=INK)
    d.text((W - 110, 515), "1 focus / jour", font=F("Medium", 28), fill=(140, 135, 138), anchor="ra")
    days = [("LUN", "Danse", (246, 200, 210)), ("MAR", "Contenu", (221, 214, 245)), ("MER", "Salle", (204, 235, 222)),
            ("JEU", "Mannequinat", (250, 226, 196)), ("VEN", "Cours de danse", (246, 200, 210)),
            ("SAM", "Libre", (236, 233, 230)), ("DIM", "Repos", (236, 233, 230))]
    y = 585
    for day, act, col in days:
        d.text((110, y + 26), day, font=F("Bold", 28), fill=(120, 112, 116), anchor="lm")
        d.rounded_rectangle((210, y, W - 110, y + 54), 14, fill=col)
        d.text((232, y + 27), act, font=F("SemiBold", 30), fill=INK, anchor="lm")
        y += 70
    mixed(d, W / 2, 1150, [("Le reste ? ", False), ("Du bonus, pas une obligation.", True)], 38, anchor="ma")
    footer(b, 4)
    return b


def s5():
    b = Image.new("RGBA", (W, H), DARK + (255,))
    rule_head(b, 2, [[("DES PASSIONS QUI", WHITE)], [("SE NOURRISSENT", CHERRY_T)]])
    d = ImageDraw.Draw(b)
    nodes = [("Danse", (W / 2, 560)), ("Sport", (W - 250, 790)), ("Mannequinat", (W / 2, 1020)), ("Contenu", (250, 790))]
    for i in range(4):   # flèches en boucle
        (x0, y0), (x1, y1) = nodes[i][1], nodes[(i + 1) % 4][1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d.line((x0 + (mx - x0) * 0.45, y0 + (my - y0) * 0.45, x1 - (x1 - mx) * 0.45, y1 - (y1 - my) * 0.45),
               fill=CHERRY_T, width=6)
        ex, ey = x1 - (x1 - mx) * 0.45, y1 - (y1 - my) * 0.45
        star(d, ex, ey, 14, CHERRY_T)
    for name, (x, y) in nodes:
        f = F("Bold", 38)
        w = f.getlength(name) + 70
        card(b, x - w / 2, y - 42, x + w / 2, y + 42, r=42)
        ImageDraw.Draw(b).text((x, y), name, font=f, fill=INK, anchor="mm")
    d = ImageDraw.Draw(b)
    lines = [[("La danse me rend ", False), ("meilleure en sport", True), (",", False)],
             [("le sport m'aide ", False), ("au mannequinat", True), (",", False)],
             [("et tout devient ", False), ("du contenu.", True)]]
    for k, ln in enumerate(lines):
        mixed(d, W / 2, 1110 + k * 50, ln, 34, anchor="ma")
    footer(b, 5)
    return b


def s6():
    b = blurred_bg(fr("plafond.jpg"), dark=0.42).convert("RGBA")
    rule_head(b, 3, [[("UN CRÉNEAU POUR", WHITE)], [("NE RIEN FAIRE", CHERRY_T)]])
    card(b, 90, 470, W - 90, 640, r=40, fill=(250, 246, 244, 245))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((120, 500, 230, 610), 26, fill=CHERRY)
    d.text((175, 555), "her", font=C.ImageFont.truetype(str(C.ROOT / "fonts" / "NotoSerifDisplay-500-italic.ttf"), 50),
           fill=BLUSH, anchor="mm")
    d.text((260, 506), "BECOMING HER", font=F("SemiBold", 28), fill=(90, 90, 90))
    d.text((W - 120, 506), "maintenant", font=F("Regular", 26), fill=(140, 140, 140), anchor="ra")
    d.text((260, 548), "Rappel", font=F("SemiBold", 38), fill=INK)
    d.text((260, 596), "Ne rien faire · 18h – 19h", font=F("Regular", 34), fill=(50, 50, 50))
    polaroid(b, fr("plafond.jpg"), W / 2, 880, 320, "c'est prévu", angle=-3, focus=(0.5, 0.35))
    d = ImageDraw.Draw(b)
    mixed(d, W / 2, 1150, [("Les 3h à fixer le plafond ?", False)], 36, anchor="ma")
    mixed(d, W / 2, 1198, [("Maintenant, elles sont prévues.", True)], 36, anchor="ma")
    footer(b, 6)
    return b


def s7():
    b = Image.new("RGBA", (W, H), (150, 20, 45, 255))
    d = ImageDraw.Draw(b)
    import math
    for k in range(-2, 14):
        x0 = k * 90
        d.line([(x0 + 22 * math.sin(y / 70), y) for y in range(0, H + 10, 10)], fill=(176, 34, 62), width=44)
    ticker(b, 0)
    ticker(b, H - 52)
    title(b, [[("À RETENIR", WHITE)], [("(ENREGISTRE)", BLUSH)]], 70, 140, 140)
    items = [[("Un jour = ", False), ("une passion", True)], [("Des passions ", False), ("qui se nourrissent", True)],
             [("Le repos, ", False), ("dans l'agenda", True)], [("Zéro ", False), ("culpabilité", True)]]
    y = 520
    for i, it in enumerate(items):
        x = 70 if i % 2 == 0 else 190
        w = 820
        cd_img = Image.new("RGBA", (w, 120), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cd_img)
        cd.rounded_rectangle((0, 0, w, 120), 22, fill=(252, 250, 248, 255))
        cd.rounded_rectangle((30, 30, 90, 90), 14, fill=CHERRY)
        cd.text((60, 60), str(i + 1), font=F("Bold", 36), fill=WHITE, anchor="mm")
        cx = 120
        for t, g in it:
            f = F("Bold" if g else "Regular", 44)
            cd.text((cx, 60), t, font=f, fill=INK, anchor="lm")
            cx += f.getlength(t)
        cd_img = cd_img.rotate(-1.2 if i % 2 else 1.0, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", b.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 90), (x + 6, y + 12), cd_img.split()[3])
        b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        b.alpha_composite(cd_img, (x, y))
        y += 165
    return b


def s8():
    b = blurred_bg(fr("face3.jpg"), dark=0.36).convert("RGBA")
    label(b, "Et toi ?", 70, 260)
    y = title(b, [[("TU JONGLES AVEC", WHITE)], [("COMBIEN DE PASSIONS ", CHERRY_T), ("?", WHITE)]], 70, 320, 112)
    d = ImageDraw.Draw(b)
    d.text((70, y + 30), "Dis-le-moi en commentaire.", font=F("Medium", 38), fill=WHITE)
    pill(b, "Enregistre", 70, y + 110)
    polaroid(b, fr("face.jpg"), 780, 960, 300, "becoming her", angle=-4, focus=(0.5, 0.2))
    footer(b, 8)
    return b


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else C.ROOT / "output" / "carrousel_passions")
    out.mkdir(parents=True, exist_ok=True)
    for i, fn in enumerate((s1, s2, s3, s4, s5, s6, s7, s8), 1):
        p = out / f"slide_{i:02d}.jpg"
        fn().convert("RGB").save(p, quality=95)
        print(p)


if __name__ == "__main__":
    main()
