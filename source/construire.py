#!/usr/bin/env python3
"""Fabrique les deux polices Sæmuelle Serif (Titre et Texte) : glyphes.py + fontes.py → fonts/*.ttf et *.woff2.
Usage : python3 source/construire.py [dossier_de_sortie]"""
import math, os, sys
from fontTools.agl import AGL2UV
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
Program = ttProgram.Program
from fontTools.ttLib.removeOverlaps import removeOverlaps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontes import FONTES
from glyphes import fabriquer
from crenage import paires
from courbes import courbes
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

VERSION = "2.010"
COPYRIGHT = 'Copyright 2026 SP Joaillerie, with Reserved Font Names "Sæmuelle" and "Saemuelle".'
LICENCE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
ACCENTS = {"acute", "grave", "circumflex", "dieresis", "cedilla", "tilde", "ring",
           "caron", "breve", "dotaccent", "hungarumlaut", "ogonek", "commaaccent", "caronvert"}
ACCENTS_BAS = {"cedilla", "ogonek", "commaaccent"}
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

# Latin-1 par composition : chaque base reçoit ses accents (aucun dessin de lettre nouveau)
_LATIN = {"a": ("grave", "acute", "circumflex", "dieresis", "tilde", "ring"), "e": ("grave", "acute", "circumflex", "dieresis"),
          "dotlessi": ("grave", "acute", "circumflex", "dieresis"), "o": ("grave", "acute", "circumflex", "dieresis", "tilde"),
          "u": ("grave", "acute", "circumflex", "dieresis"), "y": ("acute", "dieresis"), "n": ("tilde",), "c": ("cedilla",)}
for _b, _accs in _LATIN.items():
    for _bb in ((_b, _b.upper()) if _b != "dotlessi" else ("dotlessi", "I")):
        for _a in _accs:
            _nom = ("i" if _bb == "dotlessi" else _bb) + _a
            COMPOSES.setdefault(_nom, (_bb, _a))

# Europe centrale (polonais, tchèque, slovaque, hongrois, croate, slovène, roumain, turc) : composition aussi
_EC = {"caron": "CcDEeNnRrSsTZz", "acute": "CcNnSsZzRrLl", "ogonek": "AaEe", "dotaccent": "ZzI", "hungarumlaut": "OoUu",
       "ring": "Uu", "breve": "AaGg", "cedilla": "Ss", "commaaccent": "SsTt"}
for _a, _bs in _EC.items():
    for _b in _bs:
        COMPOSES.setdefault(_b + _a, (_b, _a))
COMPOSES.update({"dcaron": ("d", "caronvert"), "lcaron": ("l", "caronvert"), "Lcaron": ("L", "caronvert"),
                 "tcaron": ("t", "caronvert")})


def panose(P):
    """Classement PANOSE : texte latin, empattements « Cove » (raccordés par un congé), proportions Old Style.
    Graisse selon le rapport hauteur des capitales / épaisseur du fût (barème PANOSE) :
    7,5-10 → 5 « Book » ; 5,5-7,5 → 6 « Medium »."""
    from fontTools.ttLib.tables.O_S_2f_2 import Panose
    pa = Panose()
    pa.bFamilyType = 2            # Latin Text
    pa.bSerifStyle = 2            # Cove
    r = P["H"] / P["w"]
    pa.bWeight = 5 if r >= 7.5 else 6
    pa.bProportion = 3            # Old Style
    return pa  # les autres champs restent à 0 (« Any ») : on ne déclare que ce qu'on sait mesurer

def contour(polys, dx=0):
    pen = TTGlyphPen(None)
    for p in polys:
        pts = [(round(x + dx), round(y)) for x, y in p]
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return pen.glyph()


def lisser(font, angle_max=26.0, segment_max=50.0):
    """Polygones → vraies courbes. Un sommet « doux » (peu de virage, segments courts) devient un point de contrôle
    hors-courbe : TrueType place alors lui-même un point sur la courbe au milieu de chaque paire, et la suite de
    points définit une B-spline quadratique. Les coins (virage net, ou bord droit long : empattements, fûts) restent
    des points sur la courbe, donc des angles francs."""
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    glyf = font["glyf"]
    for nom in font.getGlyphOrder():
        g = glyf[nom]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        coords = list(g.coordinates); fins = list(g.endPtsOfContours)
        nouveaux, nflags, nfins, debut = [], [], [], 0
        for fin in fins:
            P = coords[debut:fin + 1]; debut = fin + 1; n = len(P)
            if n < 4:
                nouveaux += P; nflags += [1] * n; nfins.append(len(nouveaux) - 1); continue
            coin = []
            for i in range(n):
                a, b, c = P[i - 1], P[i], P[(i + 1) % n]
                v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
                l1, l2 = math.hypot(*v1), math.hypot(*v2)
                if l1 == 0 or l2 == 0:
                    coin.append(True); continue
                cos = (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)
                ang = math.degrees(math.acos(max(-1.0, min(1.0, cos))))
                coin.append(ang > angle_max or l1 > segment_max or l2 > segment_max)
            if any(coin):
                k = coin.index(True)
                P = P[k:] + P[:k]; coin = coin[k:] + coin[:k]
            else:                                      # une courbe fermée sans aucun coin (un « o » parfait)
                m = ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2)
                P = [m] + P[1:] + [P[0]]; coin = [True] + [False] * (n)
            nouveaux += P; nflags += [1 if c else 0 for c in coin]; nfins.append(len(nouveaux) - 1)
        g.coordinates = GlyphCoordinates([(round(x), round(y)) for x, y in nouveaux])
        g.flags = bytearray(nflags); g.endPtsOfContours = nfins
        g.recalcBounds(glyf)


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

    # signes mathématiques : même chasse, centrés (comme dans toute police bien faite)
    MATH = ("plus", "equal", "less", "greater", "multiply", "divide", "plusminus", "logicalnot")
    cible = max(largeurs[n_] for n_ in MATH)
    for n_ in MATH:
        xs_ = [x for p_ in dessins[n_][0] for x, _ in p_]
        glyphes[n_], largeurs[n_] = contour(dessins[n_][0], (cible - (max(xs_) - min(xs_))) / 2 - min(xs_)), cible

    # œ / Œ : on colle deux dessins, le flanc droit du premier sur le flanc gauche du second
    for nom, (g1, g2) in {"oe": ("o", "e"), "OE": ("O", "E")}.items():
        p1, W1 = dessins[g1]; p2, W2 = dessins[g2]
        dec = W1 - P["w"] if g2 == "e" else W1 - P["w"] - P["se"]
        polys = p1 + [[(x + dec, y) for x, y in p] for p in p2]
        glyphes[nom], largeurs[nom] = contour(polys, sb), round(dec + W2 + 2 * sb)

    # ligatures f (fi fl ff ffi ffl) : dessinées d'un tenant dans glyphes.py, rien à assembler ici

    H, XH = P["H"], P["XH"]
    W0 = 0.62 * H
    glyphes[".notdef"] = contour([[(40, 0), (40, H), (W0, H), (W0, 0)], [(80, 40), (W0 - 40, 40), (W0 - 40, H - 40), (80, H - 40)]])
    largeurs[".notdef"] = round(W0 + 40)

    ASC = P["ASC"]
    OGONEK = {"a": 0.80, "e": 0.66, "A": 0.88, "E": 0.72}           # où l'ogonek s'accroche (fraction de la chasse)
    for nom, (base, acc) in COMPOSES.items():
        larg_ = largeurs[base]
        haut = H if base[0].isupper() else (ASC if base in ("l", "b", "d", "h", "k") else XH)
        dy = 0 if acc in ACCENTS_BAS else haut + 58                  # l'accent se pose 58 au-dessus de la lettre
        dx = larg_ / 2 - 200
        if acc == "cedilla" and base in ("c", "C"):
            dx += 0.06 * larg_
        if acc == "ogonek":
            dx = larg_ * OGONEK[base] - 200
        if acc == "caronvert":                                       # ď ľ ť Ľ : virgule à droite du fût, sans monter
            dy = {"d": ASC, "l": ASC, "L": H, "t": XH * 1.2 + P["w"] * 0.75}[base] - 128
            dx = (larg_ * 0.48 if base == "L" else larg_ - 6) - 200
            if base != "L":
                larg_ += 64 if base != "t" else 40
        pen = TTGlyphPen(glyphes)
        pen.addComponent(base, (1, 0, 0, 1, 0, 0))
        pen.addComponent(acc, (1, 0, 0, 1, round(dx), round(dy)))
        glyphes[nom], largeurs[nom] = pen.glyph(), round(larg_)

    # chiffres tabulaires (fonction OpenType tnum) : même chasse pour les dix, le dessin centré dedans
    CHIFFRES = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
    l_tab = max(largeurs[c] for c in CHIFFRES)
    for c in CHIFFRES:
        pen = TTGlyphPen(glyphes)
        pen.addComponent(c, (1, 0, 0, 1, round((l_tab - largeurs[c]) / 2), 0))
        glyphes[c + ".tnum"], largeurs[c + ".tnum"] = pen.glyph(), l_tab

    ordre = [".notdef"] + sorted(n for n in glyphes if n != ".notdef")
    cmap = {AGL2UV[n]: n for n in ordre if n in AGL2UV}
    for n in ordre:
        if len(n) == 1:
            cmap[ord(n)] = n
    cmap.update({0xFB00: "f_f", 0xFB01: "f_i", 0xFB02: "f_l", 0xFB03: "f_f_i", 0xFB04: "f_f_l"})
    cmap.update({0x20: "space", 0xA0: "space", 0x27: "quotesingle", 0x131: "dotlessi", 0x153: "oe", 0x152: "OE",
                 0xB9: "onesuperior", 0xB2: "twosuperior", 0xB3: "threesuperior",
                 0x218: "Scommaaccent", 0x219: "scommaaccent", 0x21A: "Tcommaaccent", 0x21B: "tcommaaccent"})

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
        "description": P["description"],
        "manufacturer": "SP Joaillerie", "designer": "SP Joaillerie",
        "vendorURL": "https://spjoaillerie.com", "designerURL": "https://github.com/tension-atoi/saemuelle-serif",
    }, mac=False)
    fb.setupOS2(version=4, sTypoAscender=960, sTypoDescender=-280, sTypoLineGap=0, usWinAscent=1010, usWinDescent=320,
                sxHeight=XH, sCapHeight=H, fsType=0, achVendID="NONE", usWeightClass=400,
                fsSelection=0x00C0, ulCodePageRange1=0x00000013, ulCodePageRange2=0,   # Regular + USE_TYPO_METRICS ; Latin 1, Latin 2, turc
                sFamilyClass=0x0102, panose=panose(P))                                  # classe 1 « Oldstyle Serifs », sous-classe 2 « Garalde »
    fb.updateHead(fontRevision=float(VERSION))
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
    courbes(f); caler_marges(f)
    # --- GSUB : ligatures ; GPOS : crénage mesuré sur les contours (voir crenage.py)
    lettres = {c: ("U" if c.isupper() else "l") for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"}
    for n_ in ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"):
        lettres[n_] = "d"
    for n_ in ("period", "comma", "colon", "semicolon", "quotesingle", "quotedbl", "quoteright", "quoteleft", "quotedblleft",
               "quotedblright", "hyphen", "endash", "emdash", "parenleft", "parenright", "guillemotleft", "guillemotright",
               "guilsinglleft", "guilsinglright", "exclam", "question", "ellipsis"):
        lettres[n_] = "p"
    classes = {c: [c] for c in lettres}
    for nom_c, (base, _) in COMPOSES.items():
        classes["i" if base == "dotlessi" else base].append(nom_c)
    classes["i"].append("dotlessi")
    for nom_l, dern in {"f_f": "f", "f_i": "i", "f_l": "l", "f_f_i": "i", "f_f_l": "l", "c_t": "t", "s_t": "t",
                        "T_h": "h"}.items():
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
           "feature dlig {\n    sub c t by c_t;\n    sub s t by s_t;\n    sub T h by T_h;\n} dlig;\n"
           "feature tnum {\n" + "".join(f"    sub {c} by {c}.tnum;\n" for c in CHIFFRES) + "} tnum;\n"
           "feature kern {\n" + "\n".join(lignes) + "\n} kern;\n")
    larg = lambda n_: f["hmtx"][n_][0]
    carets = "".join(f"    LigatureCaretByPos {n_} {' '.join(str(round(larg(n_) * (k + 1) / m)) for k in range(m - 1))};\n"
                     for n_, m in (("f_f", 2), ("f_i", 2), ("f_l", 2), ("f_f_i", 3), ("f_f_l", 3), ("c_t", 2), ("s_t", 2), ("T_h", 2)))
    LIGAT = ("f_f", "f_i", "f_l", "f_f_i", "f_f_l", "c_t", "s_t", "T_h")
    bases = " ".join(g_ for g_ in f.getGlyphOrder() if g_ not in LIGAT and g_ != ".notdef")
    fea += "table GDEF {\n    GlyphClassDef [" + bases + "], [" + " ".join(LIGAT) + "], , ;\n" + carets + "} GDEF;\n"
    addOpenTypeFeaturesFromString(f, fea)
    # gasp : lissage (niveaux de gris) activé à toutes les tailles ; prep : contrôle de suppression des trous « smart dropout »
    gasp = newTable("gasp"); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; f["gasp"] = gasp
    prep = newTable("prep"); prep.program = Program(); prep.program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D])); f["prep"] = prep
    f["OS/2"].recalcUnicodeRanges(f)
    print(f"  crénage : {len(kern)} paires de base, {len(lignes)} paires de glyphes ; 5 ligatures f + 3 ligatures anciennes (dlig)")
    f["head"].flags |= 0b11
    f.save(chemin)
    f.flavor = "woff2"; f.save(chemin.replace(".ttf", ".woff2"))
    print(f"OK : {chemin} ({os.path.getsize(chemin)} octets, {len(ordre)} glyphes)")


if __name__ == "__main__":
    sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
    for P in FONTES:
        construire(P, sortie)
