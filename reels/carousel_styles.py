#!/usr/bin/env python3
"""Trois carrousels enregistrables @maenarbny, chacun avec un design différent.

  A. mythes   : sombre + tampons MYTHE / RÉALITÉ (Anton, cerise)
  B. echauff  : éditorial crème, serif Didone, grands numéros
  C. mannequin: conversation façon DM (bulles), fond rose pâle

Usage : python3 reels/carousel_styles.py [mythes|echauff|mannequin|all]
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import carousel as C
from carousel import A, BLUSH, CHERRY, CHERRY_T, F, H, INK, W, WHITE, cover, star

ROOT = C.ROOT
FR = ROOT / "output" / "photos" / "frames"
PH = ROOT / "output" / "photos"
BOD = str(ROOT / "fonts" / "BodoniModa-700-normal.ttf")
BOD_I = str(ROOT / "fonts" / "BodoniModa-500-italic.ttf")
BOD_R = str(ROOT / "fonts" / "BodoniModa-500-normal.ttf")


def img(p):
    return Image.open(p).convert("RGB")


def Bd(s):
    return ImageFont.truetype(BOD, s)


def Bi(s):
    return ImageFont.truetype(BOD_I, s)


def Br(s):
    return ImageFont.truetype(BOD_R, s)


def wrap(text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and font.getlength(t) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def paragraph(d, x, y, text, font, fill, maxw, lh=1.35, anchor="la"):
    for ln in wrap(text, font, maxw):
        d.text((x, y), ln, font=font, fill=fill, anchor=anchor)
        y += int(font.size * lh)
    return y


def save(slides, name):
    out = ROOT / "output" / f"carrousel_{name}"
    out.mkdir(parents=True, exist_ok=True)
    ims = []
    for i, s in enumerate(slides, 1):
        s = s.convert("RGB")
        s.save(out / f"slide_{i:02d}.jpg", quality=95)
        ims.append(s.resize((300, 375)))
    cols = 4
    rows = math.ceil(len(ims) / cols)
    g = Image.new("RGB", (cols * 310, rows * 385), (0, 0, 0))
    for k, im in enumerate(ims):
        g.paste(im, ((k % cols) * 310, (k // cols) * 385))
    g.save(out / "apercu.jpg", quality=88)
    print(out)


# ===================================================================== A. MYTHES
def grunge(seed=1):
    random.seed(seed)
    b = Image.new("RGBA", (W, H), (22, 16, 18, 255))
    n = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).convert("L")
    b = Image.composite(Image.new("RGBA", (W, H), (34, 26, 29, 255)), b, n.point(lambda v: 90 if v > 140 else 0))
    return b


def stamp(b, text, cx, cy, color, angle=-8, size=110):
    f = A(size)
    tw = f.getlength(text)
    w, h = int(tw + 70), int(size * 1.45)
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((4, 4, w - 4, h - 4), 14, outline=color + (255,), width=8)
    d.text((w / 2, h / 2), text, font=f, fill=color + (255,), anchor="mm")
    noise = Image.effect_noise((w, h), 80).point(lambda v: 0 if v > 200 else 255)
    s.putalpha(Image.composite(s.split()[3], Image.new("L", s.size, 0), noise))
    s = s.rotate(angle, expand=True, resample=Image.BICUBIC)
    b.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def mythes():
    myths = [
        ("IL FAUT COMMENCER PETITE", "Le corps apprend à tout âge. Le plus dur, c'est d'oser pousser la porte du cours."),
        ("IL FAUT ÊTRE SOUPLE", "La souplesse vient en dansant. Pas besoin de l'avoir avant de commencer."),
        ("C'EST JUSTE DU FREESTYLE", "Il y a des bases, des techniques, des fondamentaux. Le freestyle vient après."),
        ("LE RYTHME, TU L'AS OU PAS", "Le rythme, ça se travaille : écouter, compter, répéter. Comme tout le reste."),
        ("NULLE AU 1ER COURS = ABANDONNE", "Personne n'est bon au premier cours. Moi incluse. C'est le 10e qui compte."),
    ]
    slides = []
    # couverture
    b = cover(img(PH / "mur_led.jpg"), focus=(0.5, 0.3)).convert("RGBA")
    b = Image.alpha_composite(b, Image.new("RGBA", b.size, (12, 8, 10, 120)))
    d = ImageDraw.Draw(b)
    C.label(b, "Parole de prof de danse", W / 2, 640, anchor="ma")
    C.title(b, [[("5 MYTHES", WHITE)], [("SUR LA DANSE", WHITE)], [("URBAINE", CHERRY_T)]], W / 2, 700, 150,
            align="mm")
    d.text((W / 2, H - 90), "swipe  →", font=F("SemiBold", 32), fill=BLUSH, anchor="mm")
    slides.append(b)
    for i, (m, r) in enumerate(myths, 1):
        b = grunge(i)
        d = ImageDraw.Draw(b)
        d.text((70, 80), f"MYTHE N°{i}", font=F("Bold", 30), fill=(160, 150, 154))
        d.text((W - 70, 80), f"{i + 1:02d}/07", font=F("Medium", 28), fill=(160, 150, 154), anchor="ra")
        stamp(b, "MYTHE", 250, 300, (150, 140, 144), angle=-7, size=100)
        size = 118
        while len(wrap("« " + m + " »", A(size), W - 140)) > 2 and size > 80:
            size -= 6
        f = A(size)
        y = 420
        for ln in wrap("« " + m + " »", f, W - 140):
            d.text((70, y), ln, font=f, fill=(150, 140, 144))
            y += int(size * 1.1)
        d.line((70, y + 50, W - 70, y + 50), fill=(80, 70, 74), width=3)
        stamp(b, "RÉALITÉ", 310, y + 180, CHERRY_T, angle=-4, size=110)
        paragraph(d, 70, y + 320, r, F("Medium", 54), WHITE, W - 140, 1.3)
        slides.append(b)
    # CTA
    b = grunge(9)
    d = ImageDraw.Draw(b)
    C.title(b, [[("TU CROYAIS", WHITE)], [("LEQUEL ", WHITE), ("?", CHERRY_T)]], W / 2, 380, 170, align="mm")
    d.text((W / 2, 820), "Dis-moi le numéro en commentaire.", font=F("Medium", 40), fill=WHITE, anchor="mm")
    C.pill(b, "Enregistre pour ton 1er cours", W / 2, 900, anchor="m", size=28)
    d.text((W / 2, H - 90), "@maenarbny · prof de danse urbaine", font=F("Medium", 30), fill=(170, 160, 164),
           anchor="mm")
    slides.append(b)
    save(slides, "mythes")


# ===================================================================== B. ÉCHAUFFEMENT
CREAM = (246, 240, 231)
BORDEAUX = (110, 16, 36)


def frame_rule(d, n, total):
    d.line((70, 90, W - 70, 90), fill=BORDEAUX, width=2)
    d.text((70, 104), "MAENA — DANSE", font=F("Medium", 24), fill=BORDEAUX)
    d.text((W - 70, 104), f"{n} / {total}", font=F("Medium", 24), fill=BORDEAUX, anchor="ra")
    d.line((70, H - 90, W - 70, H - 90), fill=BORDEAUX, width=2)
    d.text((W / 2, H - 70), "@maenarbny", font=Bi(30), fill=BORDEAUX, anchor="ma")


def echauff():
    steps = [("Nuque & épaules", "1 min", "Roulements lents, dans les deux sens."),
             ("Bras & buste", "1 min", "Grands cercles, puis rotations du buste."),
             ("Hanches & bassin", "1 min", "Cercles de bassin, bascules avant/arrière."),
             ("Genoux & chevilles", "1 min", "Petites flexions, rotations des chevilles."),
             ("Cardio léger", "2 min", "Pas chassés, montées de genoux, sur la musique."),
             ("Grooves de base", "1 min", "Bounce et rock : le corps se cale sur le son.")]
    total = 6
    slides = []
    # couverture : photo en arche
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(b)
    frame_rule(d, 1, total)
    ph = cover(img(PH / "mur_led.jpg"), 600, 640, (0.5, 0.25))
    m = Image.new("L", ph.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 600, 940), 300, fill=255)
    b.paste(ph, ((W - 600) // 2, 170), m)
    d.text((W / 2, 870), "mon échauffement de", font=Bi(56), fill=BORDEAUX, anchor="ma")
    d.text((W / 2, 930), "7 MINUTES", font=Bd(150), fill=INK, anchor="ma")
    d.text((W / 2, 1120), "avant chaque cours de danse", font=Br(40), fill=INK, anchor="ma")
    d.text((W / 2, 1185), "— à enregistrer —", font=Bi(32), fill=BORDEAUX, anchor="ma")
    slides.append(b)
    # étapes : 3 par slide
    for page in range(2):
        b = Image.new("RGBA", (W, H), CREAM + (255,))
        d = ImageDraw.Draw(b)
        frame_rule(d, page + 2, total)
        d.text((70, 170), "Partie " + ("I" if page == 0 else "II"), font=Bi(44), fill=BORDEAUX)
        y = 280
        for k in range(3):
            n = page * 3 + k + 1
            name, dur, how = steps[n - 1]
            d.text((70, y - 20), f"{n:02d}", font=Bd(190), fill=BORDEAUX)
            d.text((330, y + 10), name, font=Bd(60), fill=INK)
            d.text((330, y + 90), dur, font=Bi(40), fill=BORDEAUX)
            paragraph(d, 330, y + 150, how, Br(36), INK, W - 400, 1.3)
            if k < 2:
                d.line((330, y + 280, W - 70, y + 280), fill=(205, 190, 180), width=2)
            y += 310
        slides.append(b)
    # citation
    b = Image.new("RGBA", (W, H), BORDEAUX + (255,))
    d = ImageDraw.Draw(b)
    d.text((W / 2, 300), "“", font=Bd(260), fill=BLUSH, anchor="ma")
    y = 540
    for ln in ["L'échauffement,", "ce n'est pas", "une option."]:
        d.text((W / 2, y), ln, font=Bd(110), fill=CREAM, anchor="ma")
        y += 135
    paragraph(d, W / 2, y + 60, "C'est ce qui te permet de danser longtemps, sans blessure.", Bi(44), BLUSH,
              W - 240, 1.3, anchor="ma")
    d.text((W / 2, H - 120), "— Maena, prof de danse urbaine", font=Br(32), fill=CREAM, anchor="ma")
    slides.append(b)
    # récap
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(b)
    frame_rule(d, 5, total)
    d.text((W / 2, 180), "En résumé", font=Bi(70), fill=BORDEAUX, anchor="ma")
    y = 320
    for n, (name, dur, _) in enumerate(steps, 1):
        d.text((150, y), f"{n:02d}", font=Bd(56), fill=BORDEAUX)
        d.text((270, y + 6), name, font=Br(50), fill=INK)
        d.text((W - 150, y + 10), dur, font=Bi(44), fill=BORDEAUX, anchor="ra")
        d.line((150, y + 92, W - 150, y + 92), fill=(205, 190, 180), width=2)
        y += 120
    d.text((W / 2, y + 40), "= 7 minutes", font=Bd(80), fill=INK, anchor="ma")
    slides.append(b)
    # CTA
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(b)
    frame_rule(d, 6, total)
    ph = cover(img(PH / "feuille.jpg"), 420, 520, (0.5, 0.35))
    b.paste(ph, ((W - 420) // 2, 200))
    d.rectangle(((W - 420) // 2 - 14, 186, (W + 420) // 2 + 14, 734), outline=BORDEAUX, width=3)
    d.text((W / 2, 800), "Enregistre-le", font=Bd(100), fill=INK, anchor="ma")
    d.text((W / 2, 930), "et fais-le avant ton prochain cours.", font=Bi(46), fill=BORDEAUX, anchor="ma")
    d.text((W / 2, 1040), "Tu t'échauffes, toi ? Dis-moi en commentaire.", font=Br(36), fill=INK, anchor="ma")
    slides.append(b)
    save(slides, "echauffement")


# ===================================================================== C. MANNEQUINAT (DM)
PALE = (252, 238, 241)


def bubble(b, text, y, me, maxw=820, size=50):
    f = F("Regular", size)
    lines = wrap(text, f, maxw - 60)
    lh = int(size * 1.3)
    h = lh * len(lines) + 40
    w = max(f.getlength(ln) for ln in lines) + 60
    x0 = W - 70 - w if me else 70
    fill = CHERRY if me else (236, 233, 235)
    col = WHITE if me else INK
    ImageDraw.Draw(b).rounded_rectangle((x0, y, x0 + w, y + h), 36, fill=fill)
    d = ImageDraw.Draw(b)
    for k, ln in enumerate(lines):
        d.text((x0 + 30, y + 20 + k * lh), ln, font=f, fill=col)
    return y + h + 26


def dm_header(b, sub="Actif(ve) maintenant"):
    d = ImageDraw.Draw(b)
    d.rectangle((0, 0, W, 190), fill=WHITE)
    d.text((70, 95), "‹", font=F("Regular", 70), fill=INK, anchor="lm")
    av = cover(img(PH / "feuille.jpg").crop((560, 700, 1060, 1200)), 90, 90, (0.5, 0.5))
    m = Image.new("L", (90, 90), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 90, 90), fill=255)
    b.paste(av, (130, 50), m)
    d.text((240, 62), "maenarbny", font=F("Bold", 36), fill=INK)
    d.text((240, 108), sub, font=F("Regular", 28), fill=(140, 135, 138))
    d.line((0, 190, W, 190), fill=(230, 225, 227), width=2)


def tip_slide(n, q, answer, extra):
    b = Image.new("RGBA", (W, H), PALE + (255,))
    dm_header(b)
    d = ImageDraw.Draw(b)
    d.text((W / 2, 270), f"CONSEIL N°{n}", font=A(64), fill=CHERRY, anchor="ma")
    y = bubble(b, q, 400, me=False)
    y = bubble(b, answer, y + 10, me=True)
    for e in extra:
        y = bubble(b, e, y, me=True)
    d.rounded_rectangle((70, H - 150, W - 70, H - 70), 40, outline=(220, 210, 214), width=3, fill=WHITE)
    d.text((110, H - 110), "Écris un message…", font=F("Regular", 34), fill=(170, 165, 168), anchor="lm")
    return b


def mannequin():
    slides = []
    # couverture : notif de DM sur photo
    b = cover(img(PH / "banc.jpg"), focus=(0.5, 0.5)).convert("RGBA")
    b = Image.alpha_composite(b, Image.new("RGBA", b.size, (10, 6, 8, 110)))
    C.title(b, [[("TU M'AS DEMANDÉ", WHITE)], [("COMMENT SE LANCER", WHITE)], [("EN MANNEQUINAT", CHERRY_T)]],
            W / 2, 520, 120, align="mm")
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((110, 180, W - 110, 330), 40, fill=(250, 246, 244))
    d.ellipse((140, 215, 220, 295), fill=CHERRY)
    d.text((180, 255), "DM", font=F("Bold", 28), fill=WHITE, anchor="mm")
    d.text((250, 210), "14 nouveaux messages", font=F("Bold", 34), fill=INK)
    d.text((250, 258), "« Tu as commencé comment ? »", font=F("Regular", 32), fill=(80, 80, 80))
    d.text((W / 2, 1000), "Mes 5 réponses, sans filtre.", font=F("SemiBold", 40), fill=WHITE, anchor="mm")
    C.pill(b, "Swipe", W / 2, 1080, anchor="m")
    slides.append(b)
    tips = [
        ("Il faut des photos pro pour commencer ?",
         "Non ! Des photos simples suffisent : lumière du jour, sans filtre, visage + silhouette.",
         ["Les agences veulent voir TA vraie tête !"]),
        ("Une agence me demande 300 € pour un book…",
         "Fuis. Une vraie agence ne te fait pas payer pour t'inscrire.",
         ["Elle gagne de l'argent quand TU travailles, pas avant."]),
        ("Comment avoir des photos sans budget ?",
         "Les collabs ! Des photographes cherchent aussi des modèles pour leur portfolio.",
         ["Chacun y gagne, personne ne paie."]),
        ("Je ne sais pas poser...",
         "Ça s'apprend. Entraîne-toi devant le miroir : 3 angles, 3 expressions, 5 minutes par jour.",
         ["Filme-toi, regarde, recommence."]),
        ("Instagram, ça sert vraiment ?",
         "C'est ton book en ligne. Soigne ta grille, montre ta personnalité.",
         ["On ne booke pas qu'un visage, on booke une personne."]),
    ]
    for i, (q, a, e) in enumerate(tips, 1):
        slides.append(tip_slide(i, q, a, e))
    # CTA
    b = Image.new("RGBA", (W, H), CHERRY + (255,))
    d = ImageDraw.Draw(b)
    C.title(b, [[("UNE QUESTION", WHITE)], [("SUR LE MANNEQUINAT", BLUSH)], [("?", WHITE)]], W / 2, 330, 120,
            align="mm")
    d.rounded_rectangle((110, 780, W - 110, 880), 50, fill=WHITE)
    d.text((W / 2, 830), "Pose-la en commentaire ↓", font=F("SemiBold", 40), fill=CHERRY, anchor="mm")
    d.text((W / 2, 960), "J'y réponds dans un prochain post.", font=F("Medium", 36), fill=WHITE, anchor="mm")
    d.text((W / 2, H - 100), "Enregistre pour plus tard  ·  @maenarbny", font=F("Medium", 30), fill=BLUSH,
           anchor="mm")
    slides.append(b)
    save(slides, "mannequinat")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in (("mythes", mythes), ("echauff", echauff), ("mannequin", mannequin)):
        if which in (name, "all"):
            fn()
