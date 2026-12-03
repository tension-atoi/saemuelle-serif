#!/usr/bin/env python3
"""Affiche de présentation : une seule image qui montre toute la famille.
Usage : affiche.py dossier_des_polices sortie.png

Rendu en 2× puis réduit (filets fins lissés). Texte composé par FreeType + Raqm/HarfBuzz :
ligatures et crénage actifs, comme dans un navigateur. La grande lettre est tracée depuis
ses vrais contours TrueType (points sur la courbe ■, points de contrôle ○)."""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageChops, ImageDraw, ImageFont

dossier, sortie = sys.argv[1], sys.argv[2]
TITRE = os.path.join(dossier, "SaemuelleSerifTitre-Regular.ttf")
TEXTE = os.path.join(dossier, "SaemuelleSerifTexte-Regular.ttf")

K = 2                                   # suréchantillonnage
LARG, HAUT = 3000, 2000
ENCRE, IVOIRE, OR, GRIS, FILET = "#12100c", "#f3ecdf", "#c29b5c", "#8a8072", "#2d2820"
img = Image.new("RGB", (LARG * K, HAUT * K), ENCRE)
dr = ImageDraw.Draw(img)
_cache = {}


def police(chemin, taille):
    cle = (chemin, taille)
    if cle not in _cache:
        _cache[cle] = ImageFont.truetype(chemin, int(taille * K), layout_engine=ImageFont.Layout.RAQM)
    return _cache[cle]


def texte(x, y, s, chemin, taille, couleur=IVOIRE, ancre="ls"):
    """y = ligne de base (ancre « ls »)."""
    dr.text((x * K, y * K), s, font=police(chemin, taille), fill=couleur, anchor=ancre)
    return dr.textlength(s, font=police(chemin, taille)) / K


def capitales(x, y, s, taille=17, couleur=OR, approche=0.22, chemin=TEXTE, droite=False, fond=False):
    """Petites étiquettes en capitales espacées (approche en fraction du corps)."""
    f = police(chemin, taille)
    larg = sum(dr.textlength(c, font=f) / K + taille * approche for c in s) - taille * approche
    if droite:
        x -= larg
    if fond:                                             # réserve : le filet s'interrompt sous l'étiquette
        dr.rectangle([(x - 8) * K, (y - taille) * K, (x + larg + 8) * K, (y + 5) * K], fill=ENCRE)
    for c in s:
        dr.text((x * K, y * K), c, font=f, fill=couleur, anchor="ls")
        x += dr.textlength(c, font=f) / K + taille * approche
    return larg


def filet(x0, y0, x1, y1, couleur=FILET, ep=1):
    dr.line([(x0 * K, y0 * K), (x1 * K, y1 * K)], fill=couleur, width=max(1, int(ep * K)))


# ── 1. La grande lettre « æ », tracée depuis ses contours ──────────────────────────
ft = TTFont(TITRE)
UPM = ft["head"].unitsPerEm
os2 = ft["OS/2"]
XH, CAP, ASC, DESC = os2.sxHeight, os2.sCapHeight, 720, -230
ech = 1.58                              # px par unité
ox, base = 105, 1440                    # origine de la lettre et ligne de base (px)
P = lambda x, y: ((ox + x * ech) * K, (base - y * ech) * K)

adv = ft["hmtx"]["ae"][0]
for xu in (0, adv):                     # chasse de la lettre
    xx = ox + xu * ech
    filet(xx, base - ASC * ech - 30, xx, base - DESC * ech + 30, FILET)
capitales(ox + adv * ech - 12, base - DESC * ech + 24, f"CHASSE  {adv}", 13, GRIS, 0.18, droite=True)

# lignes de construction, sur toute la largeur de la colonne gauche
for y_u, nom in ((ASC, "ascendante"), (CAP, "capitale"), (XH, "hauteur d'x"), (0, "ligne de base"), (DESC, "descendante")):
    yy = base - y_u * ech
    filet(70, yy, 1380, yy, OR if y_u == 0 else FILET, 1.2 if y_u == 0 else 1)
    capitales(80, yy - 9, f"{nom.upper()}  {y_u}", 13, GRIS if y_u else OR, 0.18, fond=True)

gs = ft.getGlyphSet()
pen = DecomposingRecordingPen(gs)
gs["ae"].draw(pen)


def quad(p0, p1, p2, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(1, n + 1))]


contours, sur, hors = [], [], []
cour = []
for op, args in pen.value:
    if op == "moveTo":
        cour = [args[0]]; sur.append(args[0])
    elif op == "lineTo":
        cour.append(args[0]); sur.append(args[0])
    elif op == "qCurveTo":
        pts = list(args)
        offs, fin = pts[:-1], pts[-1]
        hors.extend(offs)
        if fin is not None:
            sur.append(fin)
        p0 = cour[-1]
        for i, c in enumerate(offs):         # points implicites au milieu de deux points de contrôle
            p2 = fin if i == len(offs) - 1 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
            if p2 is None:
                p2 = ((c[0] + offs[0][0]) / 2, (c[1] + offs[0][1]) / 2)
            cour.extend(quad(p0, c, p2)); p0 = p2
    elif op in ("closePath", "endPath"):
        contours.append(cour); cour = []

# remplissage pair-impair : chaque contour est combiné en OU exclusif (les trous restent vides)
masque = Image.new("1", img.size, 0)
for c in contours:
    m = Image.new("1", img.size, 0)
    ImageDraw.Draw(m).polygon([P(*p) for p in c], fill=1)
    masque = ImageChops.logical_xor(masque, m)
img.paste(IVOIRE, (0, 0, *img.size), masque)
for c in contours:                       # contour doré par-dessus
    dr.line([P(*p) for p in c] + [P(*c[0])], fill=OR, width=int(1.4 * K))
for x, y in hors:
    cx, cy = P(x, y); r = 2.6 * K
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=OR, fill=ENCRE, width=int(1.2 * K))
for x, y in sur:
    cx, cy = P(x, y); r = 4.6 * K
    dr.rectangle([cx - r, cy - r, cx + r, cy + r], fill=OR)

# légende de la lettre
capitales(80, 110, "U+00E6  ·  ae  ·  LIGATURE", 16)
texte(80, 190, "Deux lettres collées, une seule forme.", TEXTE, 34, IVOIRE)
def legende(x, y, forme, s):
    r = (4.6 if forme == "carre" else 2.8) * K; cx, cy = x * K, (y - 7) * K
    if forme == "carre":
        dr.rectangle([cx - r, cy - r, cx + r, cy + r], fill=OR)
    else:
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=OR, fill=ENCRE, width=int(1.2 * K))
    return 18 + texte(x + 14, y, s, TEXTE, 22, GRIS) + 34
xl = 86
xl += legende(xl, 236, "carre", f"{len(sur)} points sur la courbe")
xl += legende(xl, 236, "rond", f"{len(hors)} points de contrôle")
texte(xl, 236, f"{len(contours)} contours", TEXTE, 22, GRIS)

# la plume : ellipse inclinée à 22°, qui produit pleins et déliés
import math
pcx, pcy, pa, pb = 1230, 175, 62, 13
ang = math.radians(22)
ell = [(pcx + pa * math.cos(t) * math.cos(ang) - pb * math.sin(t) * math.sin(ang),
        pcy - (pa * math.cos(t) * math.sin(ang) + pb * math.sin(t) * math.cos(ang))) for t in (i * math.pi / 60 for i in range(121))]
dr.polygon([(x * K, y * K) for x, y in ell], fill=OR)
filet(pcx - 95, pcy, pcx + 95, pcy, FILET)
filet(pcx - 95 * math.cos(ang), pcy + 95 * math.sin(ang), pcx + 95 * math.cos(ang), pcy - 95 * math.sin(ang), OR, 0.8)
capitales(pcx, pcy + 62, "PLUME  22°", 13, GRIS, 0.2) if False else capitales(pcx - 40, pcy + 62, "PLUME  22°", 13, GRIS, 0.2)
capitales(80, 1920, "TRACÉE DEPUIS LE FICHIER  ·  B-SPLINES QUADRATIQUES  ·  PLUME LARGE À 22°", 14, GRIS, 0.2)

# ── 2. Colonne droite ─────────────────────────────────────────────────────────────
X0, X1 = 1520, 2900
filet(1450, 70, 1450, 1930, FILET)
capitales(X0, 110, "SPÉCIMEN", 16)
capitales(X1, 110, "VERSION 2.001  ·  SIL OFL 1.1", 16, OR, droite=True)
filet(X0, 132, X1, 132, FILET)

texte(X0 - 8, 375, "Sæmuelle", TITRE, 255, IVOIRE)
texte(X0, 470, "Serif — Titre & Texte", TITRE, 76, OR)
texte(X0, 530, "Deux Garaldes à empattements, dessinées en code, libres.", TEXTE, 28, GRIS)

# grille de tous les caractères
cars = [chr(c) for c in sorted(TTFont(TITRE).getBestCmap()) if chr(c) not in "  "]
cols = 23
cel = (X1 - X0) / cols
y0g = 590
rangs = (len(cars) + cols - 1) // cols
for r in range(rangs + 1):
    filet(X0, y0g + r * cel, X1, y0g + r * cel, FILET)
for c in range(cols + 1):
    filet(X0 + c * cel, y0g, X0 + c * cel, y0g + rangs * cel, FILET)
for i, ch in enumerate(cars):
    r, c = divmod(i, cols)
    accent = ch in "æÆœŒß&ﬁﬂﬀﬃﬄ"
    dr.text(((X0 + (c + 0.5) * cel) * K, (y0g + r * cel + cel * 0.70) * K), ch,
            font=police(TITRE, 34), fill=OR if accent else IVOIRE, anchor="ms")
y = y0g + rangs * cel
capitales(X0, y + 34, f"{len(TTFont(TITRE).getGlyphOrder())} GLYPHES  ·  LATIN-1  ·  LIGATURES fi fl ff ffi ffl  ·  CRÉNAGE OPTIQUE", 13, GRIS, 0.2)

# deux colonnes : Titre / Texte
yc = y + 90
milieu = (X0 + X1) / 2
for x, chemin, nom, note in ((X0, TITRE, "TITRE", "Fûts 100 · contraste fort · titres, logos"),
                             (milieu + 30, TEXTE, "TEXTE", "Fûts 70 · œil plus grand · paragraphes, prix")):
    capitales(x, yc, nom, 15)
    texte(x, yc + 170, "Rg", chemin, 190, IVOIRE)
    texte(x + 260, yc + 100, "Aa Bb Gg", chemin, 52, IVOIRE)
    texte(x + 260, yc + 162, "0123456789", chemin, 52, GRIS)
    texte(x, yc + 262, note, TEXTE, 21, GRIS)
filet(milieu, yc - 20, milieu, yc + 275, FILET)

# cascade du Texte
yw = yc + 360
filet(X0, yw - 45, X1, yw - 45, FILET)
phrase = "Chaque pièce naît d'un dessin à la main, puis prend forme à l'établi : l'or est fondu, étiré, façonné."
for taille in (36, 26, 19, 14):
    capitales(X0, yw, f"{taille}", 12, OR, 0.1)
    s = phrase
    while dr.textlength(s, font=police(TEXTE, taille)) / K > X1 - X0 - 60:
        s = s[:s.rfind(" ")] + "…" if not s.endswith("…") else s[:s[:-1].rfind(" ")] + "…"
    texte(X0 + 60, yw, s, TEXTE, taille, IVOIRE)
    yw += taille * 1.55 + 14

# ligatures et crénage, en situation
yl = yw + 30
filet(X0, yl - 50, X1, yl - 50, FILET)
capitales(X0, yl - 14, "LIGATURES & CRÉNAGE", 13)
texte(X0, yl + 70, "office · affluent · fleur · AVATAR · Tonneau", TITRE, 62, IVOIRE)

# pied : mention ligne Titre en or
capitales(X1, 1920, "SP JOAILLERIE  ·  2026", 14, GRIS, 0.2, droite=True)

img = img.resize((LARG, HAUT), Image.LANCZOS)
img.save(sortie, optimize=True)
print("OK :", sortie, img.size)
