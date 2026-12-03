#!/usr/bin/env python3
"""Fabrique Fil d'Or : dessins.py  →  FilDor-Regular.ttf (+ .woff2).
Usage : python3 construire.py [dossier_de_sortie]"""
import math, os, sys
from fontTools.agl import AGL2UV
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins as d

EPAISSEUR = 70
H = EPAISSEUR / 2
UPM = 1000
NOM, NOM_PS, VERSION = "Fil d'Or", "FilDor-Regular", "1.000"
COPYRIGHT = "Copyright 2026 Les auteurs de Fil d'Or"
LICENCE_URL = "https://openfontlicense.org"

def octogone(cx, cy):
    """Octogone à sommets entiers (plats sur les axes), sens horaire. Avec EPAISSEUR=70 : sommets (±35,±15) et (±15,±35).
    Sa distance au centre en diagonale (≈35,4) dépasse H : il recouvre toujours le trait qui arrive."""
    c = round(H * 0.43)
    h = round(H)
    return [(cx+h, cy+c), (cx+h, cy-c), (cx+c, cy-h), (cx-c, cy-h), (cx-h, cy-c), (cx-h, cy+c), (cx-c, cy+h), (cx+c, cy+h)][::-1][::-1]

def quad(p, q):
    """Rectangle d'épaisseur EPAISSEUR le long du segment p→q, sens horaire."""
    dx, dy = q[0]-p[0], q[1]-p[1]
    L = math.hypot(dx, dy)
    if L == 0: return None
    nx, ny = -dy/L*H, dx/L*H
    pts = [(p[0]+nx, p[1]+ny), (q[0]+nx, q[1]+ny), (q[0]-nx, q[1]-ny), (p[0]-nx, p[1]-ny)]
    aire = sum(pts[i][0]*pts[(i+1)%4][1] - pts[(i+1)%4][0]*pts[i][1] for i in range(4))
    return pts[::-1] if aire > 0 else pts       # aire > 0 = antihoraire → on inverse

def dessiner(polylignes, decal=(0, 0)):
    pen = TTGlyphPen(None)
    for poly in polylignes:
        formes = [octogone(*pt) for pt in poly]
        formes += [quad(poly[i], poly[i+1]) for i in range(len(poly)-1)]
        for f in formes:
            if not f: continue
            pts = [(round(x+decal[0]), round(y+decal[1])) for x, y in f]
            pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    return pen.glyph()

def main(sortie):
    os.makedirs(sortie, exist_ok=True)
    dessinees = {}
    for groupe in (d.CAPS, d.MIN, d.CHIFFRES, d.PONCTUATION, d.ACCENTS):
        dessinees.update(groupe)
    dessinees["dotlessi"] = (190, [[(d.a, d.X), (d.a, d.B)]])
    dessinees[".notdef"] = (600, [[(85,35),(85,665),(515,665),(515,35),(85,35)]])   # le rectangle « glyphe manquant »

    glyphes, largeurs = {}, {}
    for nom, (adv, polys) in dessinees.items():
        glyphes[nom] = dessiner(polys); largeurs[nom] = adv

    # Glyphes composés : un accent est un *composant* (référence + décalage), pas une copie des points.
    for nom, (base, accent) in d.COMPOSES.items():
        base_reel = "dotlessi" if base == "i" else base
        majuscule = base.isupper()
        dy = 0 if accent == "cedilla" else (230 if majuscule else 0)
        dx = largeurs[base_reel] / 2 - 200
        pen = TTGlyphPen(glyphes)
        pen.addComponent(base_reel, (1, 0, 0, 1, 0, 0))
        pen.addComponent(accent, (1, 0, 0, 1, round(dx), dy))
        glyphes[nom] = pen.glyph(); largeurs[nom] = largeurs[base_reel]

    ordre = [".notdef"] + sorted(n for n in glyphes if n != ".notdef")
    cmap = {AGL2UV[n]: n for n in ordre if n in AGL2UV}
    for n in ("dotlessi",): cmap[0x131] = n
    for lettre in list(d.CAPS) + list(d.MIN):
        if len(lettre) == 1: cmap[ord(lettre)] = lettre
    cmap.update({0x20: "space", 0xA0: "space", 0x27: "quotesingle", 0x153: "oe", 0x152: "OE"})

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(ordre)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf({n: glyphes[n] for n in ordre})
    fb.setupHorizontalMetrics({n: (largeurs[n], 0) for n in ordre})     # le retrait gauche est recalculé plus bas
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    fb.setupNameTable({
        "copyright": COPYRIGHT, "familyName": NOM, "styleName": "Regular",
        "uniqueFontIdentifier": f"{VERSION};{NOM_PS}", "fullName": NOM, "version": f"Version {VERSION}",
        "psName": NOM_PS,
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                              "This license is available with a FAQ at: https://openfontlicense.org",
        "licenseInfoURL": LICENCE_URL,
        "description": "Police monoligne aux extremites facettees, dessinee en code. Licence OFL 1.1.",
    })
    fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=0,
                usWinAscent=1000, usWinDescent=300, sxHeight=500, sCapHeight=700,
                fsType=0, achVendID="NONE", usWeightClass=400)
    fb.setupPost()
    chemin = os.path.join(sortie, "FilDor-Regular.ttf")
    fb.save(chemin)

    # Fusion des contours qui se chevauchent (traits + octogones) en un seul contour propre par forme.
    def caler_marges(font):                     # marge gauche (lsb) = xMin, comme l'exige la spécification
        for n in font.getGlyphOrder():
            g = font["glyf"][n]; g.recalcBounds(font["glyf"])
            font["hmtx"][n] = (font["hmtx"][n][0], getattr(g, "xMin", 0))
    f = TTFont(chemin)
    caler_marges(f); f.save(chemin); f = TTFont(chemin)   # sans cela, removeOverlaps recale chaque dessin sur lsb=0
    removeOverlaps(f)
    caler_marges(f)
    f["head"].flags |= 0b11                     # bit 0 : origine à x=0 ; bit 1 : lsb = xMin
    f.save(chemin)
    f.flavor = "woff2"; f.save(chemin.replace(".ttf", ".woff2"))
    print("OK :", chemin, f"({os.path.getsize(chemin)} octets,", len(ordre), "glyphes)")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "fonts"))
