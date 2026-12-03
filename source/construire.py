#!/usr/bin/env python3
"""Fabrique les deux polices Sæmuelle Serif (Titre et Texte) : glyphes.py + fontes.py → fonts/*.ttf et *.woff2.
Usage : python3 source/construire.py [dossier_de_sortie]"""
import os, sys
from fontTools.agl import AGL2UV
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontes import FONTES
from glyphes import fabriquer
from crenage import paires
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

VERSION = "2.000"
COPYRIGHT = 'Copyright 2026 Les auteurs de Sæmuelle Serif, with Reserved Font Names "Sæmuelle" and "Saemuelle".'
LICENCE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
ACCENTS = {"acute", "grave", "circumflex", "dieresis", "cedilla"}
COMPOSES = {
    "agrave": ("a", "grave"), "acircumflex": ("a", "circumflex"), "adieresis": ("a", "dieresis"),
    "eacute": ("e", "acute"), "egrave": ("e", "grave"), "ecircumflex": ("e", "circumflex"), "edieresis": ("e", "dieresis"),
    "icircumflex": ("dotlessi", "circumflex"), "idieresis": ("dotlessi", "dieresis"),
    "ocircumflex": ("o", "circumflex"), "odieresis": ("o", "dieresis"),
    "ugrave": ("u", "grave"), "ucircumflex": ("u", "circumflex"), "udieresis": ("u", "dieresis"),
    "ydieresis": ("y", "dieresis"), "ccedilla": ("c", "cedilla"),
    "Agrave": ("A", "grave"), "Acircumflex": ("A", "circumflex"), "Adieresis": ("A", "dieresis"),
    "Eacute": ("E", "acute"), "Egrave": ("E", "grave"), "Ecircumflex": ("E", "circumflex"), "Edieresis": ("E", "dieresis"),
    "Icircumflex": ("I", "circumflex"), "Idieresis": ("I", "dieresis"),
    "Ocircumflex": ("O", "circumflex"), "Odieresis": ("O", "dieresis"),
    "Ugrave": ("U", "grave"), "Ucircumflex": ("U", "circumflex"), "Udieresis": ("U", "dieresis"),
    "Ydieresis": ("Y", "dieresis"), "Ccedilla": ("C", "cedilla"),
}


def contour(polys, dx=0):
    pen = TTGlyphPen(None)
    for p in polys:
        pts = [(round(x + dx), round(y)) for x, y in p]
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return pen.glyph()


def construire(P, sortie):
    recettes = fabriquer(P)
    sb = P["sb"]
    glyphes, largeurs = {}, {}
    dessins = {}
    for nom, faire in recettes.items():
        polys, W, fm, chasse = faire()
        dessins[nom] = (polys, W)
        if nom in ACCENTS:                      # accent : dessiné autour de x=0 → centré dans une chasse de 400
            glyphes[nom], largeurs[nom] = contour(polys, 200), 400
        elif nom == "space":
            glyphes[nom], largeurs[nom] = contour([]), round(W)
        else:                                   # chasse = largeur réelle du dessin + deux marges
            m = sb * fm
            x0 = min(x for p in polys for x, _ in p); x1 = max(x for p in polys for x, _ in p)
            if chasse:                          # f, j : une partie du dessin déborde volontairement
                x0, x1 = chasse
            glyphes[nom], largeurs[nom] = contour(polys, m - x0), round(x1 - x0 + 2 * m)

    # œ / Œ : on colle deux dessins, le flanc droit du premier sur le flanc gauche du second
    for nom, (g1, g2) in {"oe": ("o", "e"), "OE": ("O", "E")}.items():
        p1, W1 = dessins[g1]; p2, W2 = dessins[g2]
        dec = W1 - P["w"] if g2 == "e" else W1 - P["w"] - P["se"]
        polys = p1 + [[(x + dec, y) for x, y in p] for p in p2]
        glyphes[nom], largeurs[nom] = contour(polys, sb), round(dec + W2 + 2 * sb)

    # ligatures f : fi fl ff ffi ffl. Le crochet du f passe au-dessus de la lettre suivante : le i perd son point,
    # le l se raccorde au crochet, le deuxième f reçoit le premier sur son fût.
    H, XH, ASC, w, t = P["H"], P["XH"], P["ASC"], P["w"], P["t"]

    def pts(polys):
        return [p for poly in polys for p in poly]

    def poser(prev, nxt, nom):
        hx = max(x for x, y in pts(prev) if y > ASC * 0.8)                       # le bout du crochet
        barre = max(x for x, y in pts(prev) if XH - t * 1.5 <= y <= XH + 1)      # le bout de la barre
        if nom == "dotlessi":
            dec = barre - min(x for x, y in pts(nxt)) + 18
        elif nom == "l":
            dec = hx - min(x for x, y in pts(nxt) if y > ASC - 60) - 14
        else:                                                                   # un second f
            dec = hx - min(x for x, y in pts(nxt) if y > ASC - 120) - 12
        suite = [[(x + dec, y) for x, y in poly] for poly in nxt]
        pont = []
        if nom == "f":                                                          # barre commune
            g = min(x for x, y in pts(suite) if XH - t * 1.5 <= y <= XH + 1)
            pont = [[(barre - 6, XH - t), (barre - 6, XH), (g + 6, XH), (g + 6, XH - t)]]
        return prev + suite + pont

    LIGS = {"f_f": ["f", "f"], "f_i": ["f", "dotlessi"], "f_l": ["f", "l"],
            "f_f_i": ["f", "f", "dotlessi"], "f_f_l": ["f", "f", "l"]}
    for nom, parts in LIGS.items():
        polys = list(dessins[parts[0]][0])
        for nxt in parts[1:]:
            polys = poser(polys, dessins[nxt][0], nxt)
        xa = min(x for x, y in pts(polys)); xb = max(x for x, y in pts(polys))
        x0 = xa - sb * 0.4                                         # le f commence plus tôt que son dessin (chasse)
        glyphes[nom], largeurs[nom] = contour(polys, sb * 0.4 - xa + 0), round(xb - xa + 2 * sb * 0.4)

    H, XH = P["H"], P["XH"]
    W0 = 0.62 * H
    glyphes[".notdef"] = contour([[(40, 0), (40, H), (W0, H), (W0, 0)], [(80, 40), (W0 - 40, 40), (W0 - 40, H - 40), (80, H - 40)]])
    largeurs[".notdef"] = round(W0 + 40)

    for nom, (base, acc) in COMPOSES.items():
        dy = 0 if acc == "cedilla" else (H if base[0].isupper() else XH) + 58     # l'accent se pose 58 au-dessus de la lettre
        dx = largeurs[base] / 2 - 200
        if acc == "cedilla" and base in ("c", "C"):
            dx += 0.06 * largeurs[base]
        pen = TTGlyphPen(glyphes)
        pen.addComponent(base, (1, 0, 0, 1, 0, 0))
        pen.addComponent(acc, (1, 0, 0, 1, round(dx), round(dy)))
        glyphes[nom], largeurs[nom] = pen.glyph(), largeurs[base]

    ordre = [".notdef"] + sorted(n for n in glyphes if n != ".notdef")
    cmap = {AGL2UV[n]: n for n in ordre if n in AGL2UV}
    for n in ordre:
        if len(n) == 1:
            cmap[ord(n)] = n
    cmap.update({0xFB00: "f_f", 0xFB01: "f_i", 0xFB02: "f_l", 0xFB03: "f_f_i", 0xFB04: "f_f_l"})
    cmap.update({0x20: "space", 0xA0: "space", 0x27: "quotesingle", 0x131: "dotlessi", 0x153: "oe", 0x152: "OE"})

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(ordre)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf({n: glyphes[n] for n in ordre})
    fb.setupHorizontalMetrics({n: (largeurs[n], 0) for n in ordre})
    fb.setupHorizontalHeader(ascent=960, descent=-280)
    fb.setupNameTable({
        "copyright": COPYRIGHT, "familyName": P["nom"], "styleName": "Regular",
        "uniqueFontIdentifier": f"{VERSION};{P['ps']}", "fullName": P["nom"], "version": f"Version {VERSION}",
        "psName": P["ps"], "licenseDescription": LICENCE, "licenseInfoURL": "https://openfontlicense.org",
        "description": "Police à empattements dessinée en code (plume large). Licence OFL 1.1.",
    })
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-280, sTypoLineGap=0, usWinAscent=1010, usWinDescent=320,
                sxHeight=XH, sCapHeight=H, fsType=0, achVendID="NONE", usWeightClass=400)
    fb.setupPost()
    os.makedirs(sortie, exist_ok=True)
    chemin = os.path.join(sortie, P["fichier"] + ".ttf")
    fb.save(chemin)

    def caler_marges(font):     # marge gauche (lsb) = xMin ; sinon removeOverlaps décale les dessins
        for n in font.getGlyphOrder():
            g = font["glyf"][n]; g.recalcBounds(font["glyf"])
            font["hmtx"][n] = (font["hmtx"][n][0], getattr(g, "xMin", 0))
    f = TTFont(chemin); caler_marges(f); f.save(chemin)
    f = TTFont(chemin); removeOverlaps(f); caler_marges(f)
    # --- GSUB : ligatures ; GPOS : crénage mesuré sur les contours (voir crenage.py)
    lettres = {c: ("U" if c.isupper() else "l") for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"}
    classes = {c: [c] for c in lettres}
    for nom_c, (base, _) in COMPOSES.items():
        classes["i" if base == "dotlessi" else base].append(nom_c)
    classes["i"].append("dotlessi")
    for nom_l, dern in {"f_f": "f", "f_i": "i", "f_l": "l", "f_f_i": "i", "f_f_l": "l"}.items():
        classes[dern].append(nom_l)
    kern = paires(f, lettres, (P["H"], P["XH"]))
    lignes = []
    for (a, b), v in sorted(kern.items()):
        for ga in classes[a]:
            for gb in classes[b]:
                lignes.append(f"    pos {ga} {gb} {v};")
    fea = ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
           "feature liga {\n    sub f f i by f_f_i;\n    sub f f l by f_f_l;\n    sub f f by f_f;\n"
           "    sub f i by f_i;\n    sub f l by f_l;\n} liga;\n"
           "feature kern {\n" + "\n".join(lignes) + "\n} kern;\n")
    addOpenTypeFeaturesFromString(f, fea)
    print(f"  crénage : {len(kern)} paires de base, {len(lignes)} paires de glyphes ; 5 ligatures")
    f["head"].flags |= 0b11
    f.save(chemin)
    f.flavor = "woff2"; f.save(chemin.replace(".ttf", ".woff2"))
    print(f"OK : {chemin} ({os.path.getsize(chemin)} octets, {len(ordre)} glyphes)")


if __name__ == "__main__":
    sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
    for P in FONTES:
        construire(P, sortie)
